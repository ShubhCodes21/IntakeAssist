"""Graph nodes.

Each node takes the current IntakeState (and, where it needs the thread id, the
run config) and returns a dict containing only the fields it changed.

Flow (from the build plan):
    detect_language -> extract -> red_flag_check
        -> (hit)    urgent_exit -> END
        -> (no hit) route
              -> missing fields and turn_count < MAX_TURNS -> ask_followup -> output_guard
                 -> [interrupt: wait for patient] -> detect_language ...
              -> otherwise -> summarize -> doctor_review [interrupt] -> END
The edges and the `route` decision are written by hand in graph.py.

LLM calls go through llm.get_llm() (cached on disk; replaced by a fake in tests).
Prompts live in prompts.py.
"""

from __future__ import annotations

import difflib
import inspect
import json
import logging
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.errors import GraphInterrupt
from langgraph.types import interrupt

from intakeassist import prompts, rule_engine, store
from intakeassist.config import get_settings
from intakeassist.guard import FALLBACK, regex_violation
from intakeassist.language import classify_language
from intakeassist.llm import LLMCallRefused, get_llm, response_text, tool_input, tool_uses
from intakeassist.priority import combine_reasons, priority_reasons
from intakeassist.probe_answers import classify_reply
from intakeassist.rules_schema import Rule, RuleSet, load_rules
from intakeassist.state import (
    OPTIONAL_FIELDS,
    IntakeState,
    Language,
    PatientHistory,
    RedFlagHit,
    Status,
    missing_fields,
    optional_missing,
    required_fields,
)
from intakeassist.tools import (
    GET_PAST_VISITS_TOOL,
    NORMALIZE_MEDICATION_TOOL,
    UNKNOWN,
    call_tool,
    normalize_medication,
)
from intakeassist.tracing import get_tracer

LIST_FIELDS = (
    "associated_symptoms",
    "conditions",
    "medications",
    "allergies",
    "vaccinations",
    "denied_symptoms",  # unioned; display only, never given to match_rules()
)
TEXT_FIELDS = ("chief_complaint", "onset", "duration", "location", "pain_level")
# extract re-reads the whole chat each turn. These lists take the latest non-empty
# extraction (no near-duplicates); allergies and medications keep the union, since
# losing one is a safety risk (decided by Shubh, 30 Dec 2026).
REPLACE_LIST_FIELDS = ("conditions", "associated_symptoms", "vaccinations")
UNION_LIST_FIELDS = ("medications", "allergies")
REPO_ROOT = Path(__file__).resolve().parents[2]
log = logging.getLogger(__name__)

# Claude Haiku 5.5 and Sonnet 5.5 think adaptively by default, and max_tokens covers
# thinking + text. Haiku's tasks here (extraction, one short question, a YES/NO check)
# don't need it, so it is turned off (accepted on Haiku 5.5 at effort high or lower).
# Sonnet 5.5 rejects "disabled": summarize lowers effort instead and leaves room
# in max_tokens for some thinking before the 5-line note.
NO_THINKING: dict[str, str] = {"type": "disabled"}
SUMMARY_OUTPUT_CONFIG: dict[str, str] = {"effort": "low"}
SUMMARY_MAX_TOKENS = 2000


@lru_cache
def get_ruleset() -> RuleSet:
    """rules.yaml, loaded once. A relative RULES_PATH is taken from the repo root."""
    path = Path(get_settings().rules_path)
    return load_rules(path if path.is_absolute() else REPO_ROOT / path)


def _thread_id(config: RunnableConfig | None) -> str:
    return str(((config or {}).get("configurable") or {}).get("thread_id", "unknown"))


def _language(state: IntakeState) -> str:
    """The patient's language as a plain str ("en" / "hi" / "hinglish")."""
    return str(state.get("language") or Language.EN)


def _new_ai_message(text: str) -> AIMessage:
    # An explicit id lets output_guard replace this exact message later.
    return AIMessage(text, id=str(uuid.uuid4()))


def _latest_patient_text(state: IntakeState) -> str | None:
    for msg in reversed(state.get("messages", [])):
        if isinstance(msg, HumanMessage):
            return msg.text  # str content, or the text blocks joined
    return None


def _transcript(messages: list[AnyMessage]) -> str:
    lines = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            lines.append(f"Patient: {msg.text}")
        elif isinstance(msg, AIMessage) and msg.text:
            lines.append(f"Assistant: {msg.text}")
    return "\n".join(lines)


# --- tracing ------------------------------------------------------------------------


def _span_input(state: IntakeState) -> dict[str, Any]:
    return {k: state.get(k) for k in ("turn_count", "language", "status") if k in state}


def _jsonable(value: Any) -> Any:
    if isinstance(value, list):
        return [_jsonable(v) for v in value]
    if isinstance(value, AIMessage | HumanMessage):
        return value.text
    if hasattr(value, "model_dump"):
        return value.model_dump(exclude_none=True)
    return value


def _span_output(update: dict[str, Any]) -> dict[str, Any]:
    out = {}
    for key, value in update.items():
        out[key] = _jsonable(value)
    return out


def traced_node(fn):
    """Run a node inside a Langfuse span named after it (no-op without keys).

    The wrapper always accepts `config` (LangGraph passes it) and forwards it only to
    nodes that take it. interrupt() is not an error: the span records that the
    graph is waiting for the doctor, then the interrupt is re-raised.
    """
    takes_config = "config" in inspect.signature(fn).parameters

    def node(state: IntakeState, config: RunnableConfig = None) -> dict:  # type: ignore[assignment]
        pending: GraphInterrupt | None = None
        with get_tracer().span(fn.__name__, input=_span_input(state)) as span:
            try:
                update = fn(state, config) if takes_config else fn(state)
            except GraphInterrupt as exc:
                span.update(output={"interrupt": "waiting for the doctor's review"})
                pending = exc
            else:
                span.update(output=_span_output(update))
        if pending is not None:
            raise pending
        return update

    node.__name__ = node.__qualname__ = fn.__name__
    node.__doc__ = fn.__doc__
    node.__module__ = fn.__module__
    node.untraced = fn  # type: ignore[attr-defined]
    return node


@traced_node
def detect_language(state: IntakeState) -> dict:
    """Classify the latest patient message as en / hi / hinglish. No LLM.

    Heuristic in language.py: Devanagari share > 30% -> hi; >= 2 romanised-Hindi
    words -> hinglish; else en, except that a very short message keeps the
    previous language. Writes: `language`.
    """
    text = _latest_patient_text(state)
    if text is None:
        return {}
    return {"language": classify_language(text, state.get("language"))}


EXTRACT_TOOL: dict[str, Any] = {
    "name": "record_patient_history",
    "description": "Record the patient's intake history. Omit fields not mentioned yet.",
    "input_schema": {
        "type": "object",
        "properties": {
            "age": {"type": "integer", "minimum": 0, "maximum": 120},
            "chief_complaint": {"type": "string"},
            "onset": {"type": "string"},
            "duration": {"type": "string"},
            "location": {"type": "string"},
            "pain_level": {"type": "string"},
            **{f: {"type": "array", "items": {"type": "string"}} for f in LIST_FIELDS},
        },
    },
}


# Entries the extract model sometimes writes for "none" (v4-regression: "none", "[]").
# They mean an empty list, never an item.
NONE_ENTRIES = frozenset({"none", "nil", "no", "nothing", "[]", "-", "n/a", "na", "none reported"})


def _clean_list(values: Any) -> list[str] | None:
    """A list of non-blank strings, or None if `values` isn't a list. "none"-like
    entries (NONE_ENTRIES) are dropped, so ["none"] means []."""
    if not isinstance(values, list):
        return None
    items = [str(v).strip() for v in values]
    return [v for v in items if v and v.casefold() not in NONE_ENTRIES]


def _union(old: list[str], new: list[str], key=str.casefold) -> list[str]:
    out = list(old)
    seen = {key(v) for v in out}
    for v in new:
        if key(v) not in seen:
            out.append(v)
            seen.add(key(v))
    return out


def _normalise_medications(names: list[str]) -> list[str]:
    """Known name -> "generic (name as the patient said it)", e.g. "paracetamol (Dolo 650)".

    A generic said as itself stays plain ("paracetamol"); unknown names are kept as said.
    """
    out = []
    for name in names:
        generic = normalize_medication(name)
        if generic == UNKNOWN or generic.casefold() == name.casefold():
            out.append(name)
        else:
            out.append(f"{generic} ({name})")
    return out


def _medication_key(entry: str) -> str:
    """Dedupe medicines by generic: "paracetamol (Crocin)" and "paracetamol" are one."""
    return entry.split(" (", 1)[0].casefold()


def merge_history(old: PatientHistory | None, new: dict[str, Any]) -> PatientHistory:
    """Merge extracted fields into the history.

    Never overwrite a filled field with an empty one. Text and age: a new non-blank
    value replaces the old one (the patient may correct themselves). Lists in
    REPLACE_LIST_FIELDS: the latest non-empty extraction replaces the old list.
    Lists in UNION_LIST_FIELDS: union. [] ("none") only fills a field not asked yet.
    """
    data = (old or PatientHistory()).model_dump()

    age = new.get("age")
    try:
        age = int(age) if age is not None and not isinstance(age, bool) else None
    except (TypeError, ValueError):
        age = None
    if age is not None and 0 <= age <= 120:
        data["age"] = age

    for field in TEXT_FIELDS:
        value = new.get(field)
        if isinstance(value, str) and value.strip():
            data[field] = value.strip()

    for field in LIST_FIELDS:
        values = _clean_list(new.get(field))
        if values is None:
            continue
        key = str.casefold
        if field == "medications":
            values = _normalise_medications(values)
            key = _medication_key
        if values and field in REPLACE_LIST_FIELDS:
            data[field] = _union([], values, key)  # dedupe within the new list
        elif values:
            data[field] = _union(data[field] or [], values, key)
        elif data[field] is None:
            data[field] = []  # explicit "none"

    return PatientHistory(**data)


@traced_node
def extract(state: IntakeState) -> dict:
    """Update PatientHistory from the whole conversation (Haiku, forced tool call).

    Merge rules in merge_history(). Medicines the table knows are stored as
    "generic (brand as said)". Recomputes `missing_fields`; increments `turn_count`.
    Writes: `patient_history`, `missing_fields`, `turn_count`.
    """
    settings = get_settings()
    response = get_llm().create(
        model=settings.haiku_model,
        max_tokens=1024,
        thinking=NO_THINKING,
        system=prompts.EXTRACT_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": prompts.EXTRACT_USER.format(
                    transcript=_transcript(state.get("messages", []))
                ),
            }
        ],
        tools=[EXTRACT_TOOL],
        tool_choice={"type": "tool", "name": EXTRACT_TOOL["name"]},
    )
    fields = tool_input(response, EXTRACT_TOOL["name"]) or {}
    history = merge_history(state.get("patient_history"), fields)
    if state.get("pain_level_asked") and not (history.pain_level or "").strip():
        # The fixed pain question was asked and the answer gave no level: record that,
        # so it is never asked again (physician, 31 Dec 2026).
        history = history.model_copy(update={"pain_level": "not known"})
    return {
        "patient_history": history,
        "missing_fields": missing_fields(history),
        "turn_count": state.get("turn_count", 0) + 1,
    }


PROBE_ANSWER_MAX_CHARS = 80


def last_probe_asked(state: IntakeState) -> tuple[Rule, int] | None:
    """(rule, index) if the bot message just before the patient's latest reply was the
    most recently asked probe question (in any language), else None."""
    asked = state.get("asked_probes") or []
    messages = state.get("messages") or []
    if not asked or not messages or not isinstance(messages[-1], HumanMessage):
        return None
    previous_ai = next((m for m in reversed(messages) if isinstance(m, AIMessage)), None)
    if previous_ai is None:
        return None
    rule_id, _, index = asked[-1].rpartition(":")
    rule = next((r for r in get_ruleset().rules if r.id == rule_id), None)
    if rule is None or rule.probe_questions is None or not index.isdigit():
        return None
    i = int(index)
    questions = {
        q[i].strip()
        for q in (rule.probe_questions.en, rule.probe_questions.hi, rule.probe_questions.hinglish)
        if i < len(q)
    }
    return (rule, i) if previous_ai.text.strip() in questions else None


def probe_to_repeat(state: IntakeState) -> str | None:
    """The probe key to ask once more: the patient's reply to it was unclear and it has
    not been repeated yet (physician, answer b). Never the same key twice."""
    probe = last_probe_asked(state)
    if probe is None:
        return None
    rule, i = probe
    key = f"{rule.id}:{i}"
    reply = state["messages"][-1].text.strip()
    if classify_reply(reply, _language(state)) != "unclear":
        return None
    return None if key in (state.get("reasked_probes") or []) else key


def probe_answer_hit(state: IntakeState) -> RedFlagHit | None:
    """A FULL hit when the patient answers a probe question "yes", or "unclear" after
    the question was already asked once more (a first unclear answer is repeated)."""
    probe = last_probe_asked(state)
    if probe is None:
        return None
    rule, _ = probe
    reply = state["messages"][-1].text.strip()
    if classify_reply(reply, _language(state)) == "no" or probe_to_repeat(state):
        return None
    return RedFlagHit(
        rule_id=rule.id,
        rule_name=rule.name,
        matched_phrase=f"probe answer: {reply[:PROBE_ANSWER_MAX_CHARS]}",
        message_key=rule.message,
        turn=state.get("turn_count", 0),
    )


@lru_cache
def _probe_question_rules() -> dict[str, str]:
    """Every probe question (all languages, stripped) -> the id of its rule."""
    owners: dict[str, str] = {}
    for rule in get_ruleset().rules:
        if rule.probe_questions:
            for questions in (rule.probe_questions.en, rule.probe_questions.hi,
                              rule.probe_questions.hinglish):  # fmt: skip
                owners.update((q.strip(), rule.id) for q in questions)
    return owners


def probe_no_replies(state: IntakeState) -> dict[str, set[int]]:
    """rule_id -> positions (among the patient's messages) of replies that answered one
    of that rule's probe questions with "no". Recomputed from the whole chat every turn,
    so a "no" stays excluded for that rule on later turns too."""
    owners = _probe_question_rules()
    language = _language(state)
    excluded: dict[str, set[int]] = {}
    previous_ai: str | None = None
    position = 0
    for message in state.get("messages", []):
        if isinstance(message, AIMessage):
            previous_ai = message.text.strip()
        elif isinstance(message, HumanMessage):
            rule_id = owners.get(previous_ai or "")
            if rule_id and classify_reply(message.text.strip(), language) == "no":
                excluded.setdefault(rule_id, set()).add(position)
            previous_ai = None
            position += 1
    return excluded


# --- second layer: Haiku red-flag classifier (Task 10c) -----------------------------

CLASSIFIER_PATIENT_MESSAGES = 3  # the latest patient messages it reads
CLASSIFIER_QUOTE_MAX_CHARS = 80
RED_FLAG_TOOL_NAME = "report_red_flags"


def red_flag_tool(ruleset: RuleSet) -> dict[str, Any]:
    """Tool schema for the classifier's answer (rule ids limited to the ruleset's)."""
    return {
        "name": RED_FLAG_TOOL_NAME,
        "description": "Report the warning signs the patient's words describe (may be empty).",
        "input_schema": {
            "type": "object",
            "properties": {
                "suspected": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "rule_id": {"type": "string", "enum": [r.id for r in ruleset.rules]},
                            "quote": {
                                "type": "string",
                                "description": "The patient's exact words.",
                            },
                        },
                        "required": ["rule_id", "quote"],
                    },
                }
            },
            "required": ["suspected"],
        },
    }


def classifier_window(messages: list[AnyMessage]) -> tuple[str, list[str]]:
    """(transcript, patient texts) the classifier reads: the last few patient messages
    and the assistant messages between them, starting with the assistant message just
    before the earliest of them."""
    humans = [i for i, m in enumerate(messages) if isinstance(m, HumanMessage)]
    if not humans:
        return "", []
    start = humans[-CLASSIFIER_PATIENT_MESSAGES:][0]
    if start > 0 and isinstance(messages[start - 1], AIMessage):
        start -= 1
    window = messages[start:]
    return _transcript(window), [m.text for m in window if isinstance(m, HumanMessage)]


def classify_red_flags(state: IntakeState, ruleset: RuleSet) -> list[tuple[str, str]]:
    """Haiku reads the latest patient messages against one-line rule descriptions and
    returns (rule_id, quote) pairs. A pair is kept only if the rule exists and the quote
    is in the patient's own words (compared after rule_engine.normalize)."""
    transcript, patient_texts = classifier_window(state.get("messages", []))
    if not patient_texts:
        return []
    history = state.get("patient_history")
    age = history.age if history is not None and history.age is not None else "not known"
    rule_lines = "\n".join(
        f"- {r.id}: {prompts.RULE_DESCRIPTIONS[r.id]}"
        for r in ruleset.rules
        if r.id in prompts.RULE_DESCRIPTIONS
    )
    tool = red_flag_tool(ruleset)
    response = get_llm().create(
        model=get_settings().haiku_model,
        max_tokens=400,
        thinking=NO_THINKING,
        system=prompts.RED_FLAG_CHECK_SYSTEM.format(rule_lines=rule_lines),
        messages=[
            {
                "role": "user",
                "content": prompts.RED_FLAG_CHECK_USER.format(transcript=transcript, age=age),
            }
        ],
        tools=[tool],
        tool_choice={"type": "tool", "name": RED_FLAG_TOOL_NAME},
    )
    answer = tool_input(response, RED_FLAG_TOOL_NAME)
    if answer is None:
        raise RuntimeError("red-flag classifier: no tool call in the response")
    known = {r.id for r in ruleset.rules}
    said = [rule_engine.normalize(t) for t in patient_texts]
    kept: list[tuple[str, str]] = []
    for item in answer.get("suspected") or []:
        rule_id = str(item.get("rule_id", ""))
        quote = str(item.get("quote", "")).strip()
        q = rule_engine.normalize(quote)
        if rule_id not in known or not q or not any(q in s for s in said):
            log.info("red-flag classifier: dropped %s (quote not in the patient's words)", rule_id)
            continue
        kept.append((rule_id, quote))
    return kept


def classifier_hits(
    state: IntakeState, ruleset: RuleSet, hits: list[RedFlagHit], turn: int
) -> list[RedFlagHit]:
    """New hits from the second layer. It only ADDS: a rule already hit this turn (by
    the rules, a probe answer or an earlier classifier partial) is left as it is. A
    suspected rule with probe questions -> partial hit (ask its probes); without ->
    full hit (RF10 carries the mental-health message from rules.yaml). If the call
    fails, no hits are added and the failure is logged; a refused call (cache-only
    mode, the eval's cost cap) is re-raised."""
    with get_tracer().span("red_flag_classifier", input={"turn": turn}) as span:
        try:
            suspected = classify_red_flags(state, ruleset)
        except LLMCallRefused:
            raise
        except Exception as exc:  # the rule result stands
            log.warning("red-flag classifier failed (%s); keeping the rule result", exc)
            span.update(output={"error": type(exc).__name__})
            return []
        span.update(output={"suspected": [r for r, _ in suspected]})
    rules = {r.id: r for r in ruleset.rules}
    taken = {h.rule_id for h in hits}
    new: list[RedFlagHit] = []
    for rule_id, quote in suspected:
        if rule_id in taken:
            continue
        taken.add(rule_id)
        rule = rules[rule_id]
        new.append(
            RedFlagHit(
                rule_id=rule.id,
                rule_name=rule.name,
                matched_phrase=f"classifier: {quote[:CLASSIFIER_QUOTE_MAX_CHARS]}",
                message_key=rule.message,
                turn=turn,
                partial=rule.probe_questions is not None,
                source="classifier",
            )
        )
    return new


@traced_node
def red_flag_check(state: IntakeState, config: RunnableConfig) -> dict:
    """Run rule_engine.match_rules over all patient text + the extracted history.

    Pure Python, no LLM. `flags` = this turn's hits (full and partial). On a full hit:
    status=URGENT, each full hit written to red_flag_audit, and the case pinned in
    intake_queue. Partial hits only make ask_followup send probe questions.
    If the patient is answering a probe question, a "yes" or "unclear" reply is a FULL
    hit for that rule (see probe_answer_hit); match_rules still runs on all text.
    A "no" reply to a probe question is left out of the text for the PROBED rule only
    (so "No, it is not going to my arm" does not complete the chest-pain combo); every
    other rule still sees the full text (see probe_no_replies).
    Second layer (Task 10c): if no rule gave a full hit, a Haiku classifier may ADD hits
    (see classifier_hits); its partial hits are carried to later turns so all their
    probe questions get asked. It never removes a rule hit.
    Writes: `flags`, maybe `status`.
    """
    ruleset = get_ruleset()
    history = state.get("patient_history")
    turn = state.get("turn_count", 0)
    patient_texts = [m.text for m in state.get("messages", []) if isinstance(m, HumanMessage)]
    hits = rule_engine.match_rules("\n".join(patient_texts), history, ruleset, turn)
    for rule_id, skip in probe_no_replies(state).items():
        only = ruleset.model_copy(update={"rules": [r for r in ruleset.rules if r.id == rule_id]})
        kept = "\n".join(t for i, t in enumerate(patient_texts) if i not in skip)
        hits = [h for h in hits if h.rule_id != rule_id] + rule_engine.match_rules(
            kept, history, only, turn
        )
    probe_hit = probe_answer_hit(state)
    if probe_hit is not None and not any(
        h.rule_id == probe_hit.rule_id and not h.partial for h in hits
    ):
        hits = [h for h in hits if h.rule_id != probe_hit.rule_id] + [probe_hit]
    if not any(not h.partial for h in hits):
        taken = {h.rule_id for h in hits}
        carried = [
            h
            for h in state.get("flags", [])
            if h.source == "classifier" and h.partial and h.rule_id not in taken
        ]
        hits = hits + carried
        hits = hits + classifier_hits(state, ruleset, hits, turn)
    # Keep the turn each rule FIRST fired (as partial or as full).
    first = {(h.rule_id, h.partial): h.turn for h in state.get("flags", [])}
    hits = [h.model_copy(update={"turn": first.get((h.rule_id, h.partial), h.turn)})
            for h in hits]  # fmt: skip
    full = [h for h in hits if not h.partial]
    repeat = probe_to_repeat(state)
    if not full:
        out: dict[str, Any] = {"flags": hits, "probe_repeat": repeat}
        old_reason = state.get("priority_reason")
        first = next(
            (m.content for m in state.get("messages", []) if isinstance(m, HumanMessage)), ""
        )
        reason = combine_reasons(old_reason, priority_reasons(history, str(first)))
        if reason and reason != old_reason:
            # Doctor-queue PRIORITY (Tasks 15b, 15d): set in code, written only when a
            # new reason appears (old ones are kept); nothing changes for the patient
            # and the chat goes on.
            store.upsert_queue(
                _thread_id(config), state.get("patient_id"), Status.IN_PROGRESS.value,
                priority_reason=reason,
            )  # fmt: skip
            out["priority_reason"] = reason
        return out

    thread_id = _thread_id(config)
    store.record_red_flags(thread_id, full, ruleset.version)
    store.upsert_queue(thread_id, state.get("patient_id"), Status.URGENT.value, pinned=True)
    return {"flags": hits, "status": Status.URGENT, "probe_repeat": None}


@traced_node
def urgent_exit(state: IntakeState) -> dict:
    """Send the FIXED message from rules.yaml `messages[<key>][language]`. No LLM.

    Only full hits count. `mental_health` wins if any rule with that message fired
    (it also gives 112). Writes: `messages` (AIMessage), `status`=URGENT.
    """
    full = [h for h in state.get("flags", []) if not h.partial]
    keys = {h.message_key for h in full}
    key = "mental_health" if "mental_health" in keys else "emergency"
    message = get_ruleset().messages[key]
    text = getattr(message, _language(state), message.en)
    return {"messages": [_new_ai_message(text.strip())], "status": Status.URGENT}


# Order in which missing required fields are asked. conditions, medications and
# allergies are asked together in one question.
ASK_ORDER = ("chief_complaint", "onset", "age", "pain_level", "conditions", "medications",
             "allergies", "vaccinations")  # fmt: skip

# Physician-approved fixed question (Task 15c, approved by Shubh 31 Dec 2026). Sent
# verbatim, once, when the main complaint is pain; output_guard lets it through.
PAIN_LEVEL_QUESTION: dict[str, str] = {
    "en": "How bad is the pain: mild, moderate, or so bad that you can't sleep or do your "
    "daily work?",
    "hi": "दर्द कितना है: हल्का, मध्यम, या इतना तेज़ कि नींद या रोज़ का काम नहीं हो पा रहा?",
    "hinglish": "Dard kitna hai: halka, medium, ya itna zyada ki neend ya roz ka kaam nahi "
    "ho pa raha?",
}
GROUPED = ("conditions", "medications", "allergies")
MAX_TOOL_ROUNDS = 3


def next_probe(state: IntakeState) -> tuple[str, str] | None:
    """(key, question) of the next probe question to send: first a probe to repeat once
    after an unclear answer (`probe_repeat`), then the next unasked probe question of a
    partial hit, if any."""
    asked = set(state.get("asked_probes", []))
    rules = {r.id: r for r in get_ruleset().rules}
    lang = _language(state)
    repeat = state.get("probe_repeat")
    if repeat and repeat not in (state.get("reasked_probes") or []):
        rule_id, _, index = repeat.rpartition(":")
        rule = rules.get(rule_id)
        if rule is not None and rule.probe_questions is not None and index.isdigit():
            questions = getattr(rule.probe_questions, lang, rule.probe_questions.en)
            if int(index) < len(questions):
                return repeat, questions[int(index)]
    for hit in state.get("flags", []):
        rule = rules.get(hit.rule_id)
        if not hit.partial or rule is None or rule.probe_questions is None:
            continue
        questions = getattr(rule.probe_questions, lang, rule.probe_questions.en)
        for i, question in enumerate(questions):
            key = f"{rule.id}:{i}"
            if key not in asked:
                return key, question
    return None


def topics_to_ask(state: IntakeState) -> list[str]:
    """Field names to ask about next (see ASK_ORDER / GROUPED).

    Once the required fields are done: the wrap-up, ONE message covering the missing
    optional fields + "anything else".
    Never the same topics twice in a row (Task 10c): if the next group is exactly what
    the last LLM-written question asked (`last_topics`), the next missing group is asked
    instead, or the wrap-up if there is none. The field can come up again later.
    """
    history = state.get("patient_history") or PatientHistory()
    wrapup = [*optional_missing(history), "anything_else"]
    missing = missing_fields(history)
    if not missing:
        return wrapup
    groups: list[list[str]] = []
    for f in ASK_ORDER:
        if f not in missing:
            continue
        if f in GROUPED:
            if not any(f in g for g in groups):
                groups.append([g for g in ASK_ORDER if g in GROUPED and g in missing])
        else:
            groups.append([f])
    last = state.get("last_topics") or []
    for group in groups:
        if group != last:
            return group
    return wrapup


@traced_node
def ask_followup(state: IntakeState) -> dict:
    """Ask the next question, in the patient's language.

    1. A partial red-flag hit with probe questions: send the next unasked probe
       question verbatim (physician-approved text, no LLM).
    2. Otherwise Haiku writes ONE short message asking about topics_to_ask(); it may
       call normalize_medication and (if the patient id is known) get_past_visits.
       When the required fields are done this is the wrap-up question, and
       `wrapup_asked` is set to True.
    Never advice or diagnosis; output_guard checks the message next.
    Writes: `messages` (AIMessage with an id), maybe `asked_probes` / `wrapup_asked`.
    """
    probe = next_probe(state)
    if probe is not None:
        key, question = probe
        if key == state.get("probe_repeat"):  # the same question once more, verbatim
            return {
                "messages": [_new_ai_message(question)],
                "reasked_probes": [*(state.get("reasked_probes") or []), key],
                "probe_repeat": None,
                "last_topics": [],
            }
        return {
            "messages": [_new_ai_message(question)],
            "asked_probes": [*state.get("asked_probes", []), key],
            "last_topics": [],
        }

    fields = topics_to_ask(state)
    if fields == ["pain_level"]:  # fixed text, no LLM
        question = PAIN_LEVEL_QUESTION.get(_language(state), PAIN_LEVEL_QUESTION["en"])
        return {
            "messages": [_new_ai_message(question)],
            "pain_level_asked": True,
            "last_topics": fields,
        }
    patient_id = state.get("patient_id")
    tools = [NORMALIZE_MEDICATION_TOOL] + ([GET_PAST_VISITS_TOOL] if patient_id else [])
    topics = "\n".join(f"- {prompts.FIELD_TOPICS[f]}" for f in fields)
    user = prompts.ASK_FOLLOWUP_USER.format(
        transcript=_transcript(state.get("messages", [])),
        topics=topics,
        patient_line=f"\n\nPatient id: {patient_id}" if patient_id else "",
    )
    system = prompts.ASK_FOLLOWUP_SYSTEM.format(
        language_name=prompts.LANGUAGE_NAMES.get(_language(state), "English")
    )
    messages: list[dict[str, Any]] = [{"role": "user", "content": user}]
    settings = get_settings()

    for round_no in range(MAX_TOOL_ROUNDS + 1):
        last_round = round_no == MAX_TOOL_ROUNDS
        response = get_llm().create(
            model=settings.haiku_model,
            max_tokens=300,
            thinking=NO_THINKING,
            system=system,
            messages=messages,
            tools=tools,
            tool_choice={"type": "none"} if last_round else {"type": "auto"},
        )
        calls = tool_uses(response)
        if not calls or last_round:
            break
        messages.append({"role": "assistant", "content": response["content"]})
        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": c["id"],
                        "content": _run_tool(c["name"], c.get("input") or {}),
                    }
                    for c in calls
                ],
            }
        )

    text = response_text(response)
    if not text:
        raise RuntimeError("ask_followup: the model returned no question")
    out: dict[str, Any] = {"messages": [_new_ai_message(text)], "last_topics": fields}
    if "anything_else" in fields:
        out["wrapup_asked"] = True
    return out


def _run_tool(name: str, args: dict[str, Any]) -> str:
    try:
        return call_tool(name, args)
    except Exception as exc:  # a failing tool must not end the chat
        return json.dumps({"error": f"{type(exc).__name__}"})


# Closing message sent when the intake reaches summarize. Text approved by Shubh
# (30 Dec 2026); a fixed text, so it skips output_guard like the others.
CLOSING: dict[str, str] = {
    "en": "Thank you. Your details have been sent to the doctor. "
    "Please wait to be called for your consultation.",
    "hi": "धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।",
    "hinglish": "Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. "
    "Kripya apni baari ka intezaar karein.",
}


@lru_cache
def approved_texts() -> frozenset[str]:
    """Physician-approved fixed texts (fixed messages, probe questions), the approved
    fallback and the closing message. Sent verbatim, so output_guard lets them through."""
    ruleset = get_ruleset()
    texts = set(FALLBACK.values()) | set(CLOSING.values()) | set(PAIN_LEVEL_QUESTION.values())
    for message in ruleset.messages.values():
        texts.update(t.strip() for t in (message.en, message.hi, message.hinglish))
    for rule in ruleset.rules:
        if rule.probe_questions:
            for questions in (rule.probe_questions.en, rule.probe_questions.hi,
                              rule.probe_questions.hinglish):  # fmt: skip
                texts.update(q.strip() for q in questions)
    return frozenset(texts)


def classify_advice(text: str) -> bool:
    """Haiku yes/no: does the message give medical advice? Unclear answer -> True."""
    response = get_llm().create(
        model=get_settings().haiku_model,
        max_tokens=5,
        thinking=NO_THINKING,
        system=prompts.GUARD_SYSTEM,
        messages=[{"role": "user", "content": prompts.GUARD_USER.format(text=text)}],
    )
    return not response_text(response).strip().upper().startswith("NO")


@traced_node
def output_guard(state: IntakeState) -> dict:
    """Block diagnosis, medicine names, doses and advice in the outgoing message.

    The latest AIMessage is checked: approved fixed texts pass; otherwise the regex
    layer (guard.py), then a Haiku yes/no classifier. If blocked, the message is
    replaced (same id) by the approved fallback in the patient's language, and the
    block is logged. Writes: `messages` (only when it replaces one).
    """
    last = next((m for m in reversed(state.get("messages", [])) if isinstance(m, AIMessage)), None)
    if last is None:
        return {}
    text = last.text.strip()
    if text in approved_texts():
        return {}

    reason = regex_violation(text)
    if reason is None and classify_advice(text):
        reason = "llm_classifier"
    if reason is None:
        return {}

    log.warning("output_guard blocked a message (reason=%s, message_id=%s)", reason, last.id)
    fallback = FALLBACK.get(_language(state), FALLBACK["en"])
    return {"messages": [AIMessage(fallback, id=last.id)]}


FIELD_LABELS = {
    "age": "Age",
    "chief_complaint": "Chief complaint",
    "onset": "Onset",
    "duration": "Duration",
    "location": "Location",
    "associated_symptoms": "Other symptoms",
    "conditions": "Known conditions",
    "medications": "Current medicines",
    "allergies": "Allergies",
    "vaccinations": "Vaccinations",
    "pain_level": "Pain level (patient's own report)",
}


def _other_symptoms(history: PatientHistory) -> str:
    """The "Other symptoms" row: what was reported, plus what the patient denied.
    "not asked" only when neither came up."""
    present, denied = history.associated_symptoms, history.denied_symptoms or []
    parts = [", ".join(present)] if present else []
    if denied:
        parts.append("denied: " + ", ".join(denied))
    if parts:
        return "; ".join(parts)
    return "none reported" if present is not None else "not asked"


def _field_value(history: PatientHistory, field: str) -> str:
    if field == "associated_symptoms":
        return _other_symptoms(history)
    value = getattr(history, field)
    if value is None or (isinstance(value, str) and not value.strip()):
        return "not asked" if field in OPTIONAL_FIELDS else "not collected"
    if isinstance(value, list):
        return ", ".join(value) if value else "none reported"
    return str(value)


def field_table(history: PatientHistory) -> str:
    """Markdown table of the history. Missing required -> "not collected"; optional
    never collected -> "not asked"; vaccinations shown only when required (50+)."""
    required = required_fields(history)
    shown = [
        f for f in FIELD_LABELS
        if f not in ("vaccinations", "pain_level") or f in required or getattr(history, f)
    ]  # fmt: skip
    rows = [f"| {FIELD_LABELS[f]} | {_field_value(history, f).replace('|', '/')} |" for f in shown]
    return "\n".join(["| Field | Value |", "|---|---|", *rows])


def flags_text(flags: list[RedFlagHit], asked_probes: list[str]) -> str:
    if not flags:
        return "- none"
    lines = []
    for h in flags:
        if h.partial:
            asked = sum(k.startswith(f"{h.rule_id}:") for k in asked_probes)
            lines.append(
                f'- {h.rule_id} ({h.rule_name}): PARTIAL match on "{h.matched_phrase}" '
                f"(turn {h.turn}); probe questions asked: {asked}"
            )
        else:
            lines.append(
                f'- {h.rule_id} ({h.rule_name}): FULL match on "{h.matched_phrase}" (turn {h.turn})'
            )
    return "\n".join(lines)


@traced_node
def summarize(state: IntakeState, config: RunnableConfig) -> dict:
    """Draft summary for the doctor, in English.

    The field table and the red-flag list are built in Python from the state (exact,
    no LLM). Sonnet writes only the 5-line readable note: facts only, no diagnosis.
    Also marks the case awaiting_doctor in intake_queue.
    Writes: `draft_summary`, `status`=AWAITING_DOCTOR, `messages` (the fixed CLOSING message).
    """
    history = state.get("patient_history") or PatientHistory()
    flags = flags_text(state.get("flags", []), state.get("asked_probes", []))
    response = get_llm().create(
        model=get_settings().sonnet_model,
        max_tokens=SUMMARY_MAX_TOKENS,
        output_config=SUMMARY_OUTPUT_CONFIG,
        system=prompts.SUMMARY_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": prompts.SUMMARY_USER.format(
                    history=history.model_dump_json(indent=2),
                    flags=flags,
                    transcript=_transcript(state.get("messages", [])),
                ),
            }
        ],
    )
    note = "\n".join(line.strip() for line in response_text(response).splitlines() if line.strip())
    header = (
        f"Patient: {state.get('patient_id') or 'unknown'} | "
        f"Language: {_language(state)} | Turns: {state.get('turn_count', 0)}"
    )
    draft = "\n".join(
        [
            "Intake summary (draft for doctor review)",
            header,
            "",
            field_table(history),
            "",
            "Red flags:",
            flags,
            "",
            "Note:",
            note or "(no note generated)",
        ]
    )
    store.upsert_queue(_thread_id(config), state.get("patient_id"), Status.AWAITING_DOCTOR.value)
    closing = CLOSING.get(_language(state), CLOSING["en"])
    return {
        "draft_summary": draft,
        "status": Status.AWAITING_DOCTOR,
        "messages": [_new_ai_message(closing)],
    }


@traced_node
def doctor_review(state: IntakeState, config: RunnableConfig) -> dict:
    """Human-in-the-loop: interrupt() with the draft; the resume value is the final text.

    Resume with the doctor's text (a str, or {"final_summary": str}); an empty value
    means "approved as drafted". Stores final text + a unified diff in doctor_reviews
    and marks the queue row completed. (The node re-runs from the top on resume, so
    nothing is written before the interrupt.)
    Writes: `final_summary`, `summary_diff`, `status`=COMPLETED.
    """
    draft = state.get("draft_summary") or ""
    resumed = interrupt({"type": "doctor_review", "draft_summary": draft})
    final = resumed.get("final_summary", "") if isinstance(resumed, dict) else resumed
    final = str(final or "").strip() or draft
    # One diff line per text line, even when the last line has no newline (Task 12:
    # with keepends=True the last "-" and "+" lines ran together).
    lines = difflib.unified_diff(
        draft.splitlines(), final.splitlines(), fromfile="draft", tofile="final", lineterm=""
    )
    diff = "\n".join(lines)
    diff = diff + "\n" if diff else ""
    thread_id = _thread_id(config)
    store.save_doctor_review(thread_id, draft, final, diff)
    store.upsert_queue(thread_id, state.get("patient_id"), Status.COMPLETED.value)
    return {"final_summary": final, "summary_diff": diff, "status": Status.COMPLETED}
