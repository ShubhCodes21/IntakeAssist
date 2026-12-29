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

import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langchain_core.runnables import RunnableConfig

from intakeassist import prompts, rule_engine, store
from intakeassist.config import get_settings
from intakeassist.language import classify_language
from intakeassist.llm import get_llm, tool_input
from intakeassist.rules_schema import RuleSet, load_rules
from intakeassist.state import (
    IntakeState,
    Language,
    PatientHistory,
    Status,
    missing_fields,
)
from intakeassist.tools import UNKNOWN, normalize_medication

LIST_FIELDS = ("associated_symptoms", "conditions", "medications", "allergies", "vaccinations")
TEXT_FIELDS = ("chief_complaint", "onset", "duration", "location")
REPO_ROOT = Path(__file__).resolve().parents[2]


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
            **{f: {"type": "array", "items": {"type": "string"}} for f in LIST_FIELDS},
        },
    },
}


def _clean_list(values: Any) -> list[str] | None:
    """A list of non-blank strings, or None if `values` isn't a list."""
    if not isinstance(values, list):
        return None
    return [str(v).strip() for v in values if str(v).strip()]


def _union(old: list[str], new: list[str]) -> list[str]:
    out = list(old)
    seen = {v.casefold() for v in out}
    for v in new:
        if v.casefold() not in seen:
            out.append(v)
            seen.add(v.casefold())
    return out


def _normalise_medications(names: list[str]) -> list[str]:
    """Known brand/generic -> generic name; unknown names are kept as said."""
    out = []
    for name in names:
        generic = normalize_medication(name)
        out.append(name if generic == UNKNOWN else generic)
    return out


def merge_history(old: PatientHistory | None, new: dict[str, Any]) -> PatientHistory:
    """Merge extracted fields into the history.

    Never overwrite a filled field with an empty one. Text and age: a new non-blank
    value replaces the old one (the patient may correct themselves). Lists: union;
    [] ("none") only fills a field that wasn't asked yet.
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
        if field == "medications":
            values = _normalise_medications(values)
        if values:
            data[field] = _union(data[field] or [], values)
        elif data[field] is None:
            data[field] = []  # explicit "none"

    return PatientHistory(**data)


def extract(state: IntakeState) -> dict:
    """Update PatientHistory from the whole conversation (Haiku, forced tool call).

    Merge rules in merge_history(). Medicines are normalised to generic names where
    the table knows them. Recomputes `missing_fields`; increments `turn_count`.
    Writes: `patient_history`, `missing_fields`, `turn_count`.
    """
    settings = get_settings()
    response = get_llm().create(
        model=settings.haiku_model,
        max_tokens=1024,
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
    return {
        "patient_history": history,
        "missing_fields": missing_fields(history),
        "turn_count": state.get("turn_count", 0) + 1,
    }


def red_flag_check(state: IntakeState, config: RunnableConfig | None = None) -> dict:
    """Run rule_engine.match_rules over all patient text + the extracted history.

    Pure Python, no LLM. `flags` = this turn's hits (full and partial). On a full hit:
    status=URGENT, each full hit written to red_flag_audit, and the case pinned in
    intake_queue. Partial hits only make ask_followup send probe questions.
    Writes: `flags`, maybe `status`.
    """
    ruleset = get_ruleset()
    text = "\n".join(m.text for m in state.get("messages", []) if isinstance(m, HumanMessage))
    hits = rule_engine.match_rules(
        text, state.get("patient_history"), ruleset, state.get("turn_count", 0)
    )
    full = [h for h in hits if not h.partial]
    if not full:
        return {"flags": hits}

    thread_id = _thread_id(config)
    store.record_red_flags(thread_id, full, ruleset.version)
    store.upsert_queue(thread_id, state.get("patient_id"), Status.URGENT.value, pinned=True)
    return {"flags": hits, "status": Status.URGENT}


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


def ask_followup(state: IntakeState) -> dict:
    """Ask ONE question (Haiku) for the most important missing field, in the patient's language.

    Tools available to the model: normalize_medication (brand -> generic table) and
    get_past_visits (synthetic Postgres). Never diagnose, never suggest medicines or doses.
    Writes: `messages` (draft AIMessage, checked by output_guard before the patient sees it).
    """
    # TODO
    return {}


def output_guard(state: IntakeState) -> dict:
    """Block diagnosis or dosing advice in the outgoing message.

    Regex first (mg, "take X tablet", "you have <disease>", Hindi equivalents), then a
    Haiku yes/no classifier. If blocked, replace with a safe fallback question.
    After this, the graph interrupts to wait for the patient's reply.
    Writes: `messages` (possibly a replacement).
    """
    # TODO
    return {}


def summarize(state: IntakeState) -> dict:
    """Sonnet writes a structured English history + a 5-line readable note for the doctor.

    Only facts from PatientHistory/conversation; no diagnosis. Writes: `draft_summary`,
    `status`=AWAITING_DOCTOR.
    """
    # TODO
    return {}


def doctor_review(state: IntakeState) -> dict:
    """Human-in-the-loop: `interrupt()` with the draft; resume with the doctor's edited text.

    Store final text + diff in doctor_reviews. Writes: `final_summary`, `summary_diff`,
    `status`=COMPLETED.
    """
    # TODO: from langgraph.types import interrupt; edited = interrupt({...})
    return {}
