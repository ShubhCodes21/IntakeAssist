"""Task 7: end-to-end conversations through the compiled graph.

Real nodes, real rule engine, real routing, real output_guard regexes. Only the LLM is
scripted (ScriptedLLM) and the database writes are recorded instead of sent, except in
the last test, which uses the real Postgres checkpointer and tables (marked `db`).

One patient message = one graph run (START ... output_guard/urgent_exit -> END);
the checkpointer carries state between runs. summarize -> doctor_review pauses with
interrupt() and is resumed with the doctor's text.
"""

from __future__ import annotations

import uuid
from typing import Any

import psycopg
import pytest
from conftest import FakeLLM, text_response, tool_response
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from intakeassist import llm, nodes, prompts, store
from intakeassist.config import get_settings
from intakeassist.db import close_pool, make_serializer
from intakeassist.graph import build_graph
from intakeassist.guard import FALLBACK
from intakeassist.nodes import CLOSING, get_ruleset
from intakeassist.state import Status

NOTE = "\n".join(f"Line {i}." for i in range(1, 6))


class ScriptedLLM(FakeLLM):
    """Answers by call type: extract (queued tool inputs), ask_followup (queued
    questions), the guard classifier ("NO" unless told otherwise), summarize (NOTE)."""

    def __init__(self, extracts: list[dict], asks: list[str], guard: str = "NO") -> None:
        super().__init__()
        self.extracts, self.asks, self.guard = list(extracts), list(asks), guard
        self.respond_with(self._answer)

    def kind(self, call: dict[str, Any]) -> str:
        tools = call.get("tools") or []
        if tools and tools[0]["name"] == "record_patient_history":
            return "extract"
        if call["system"] == prompts.GUARD_SYSTEM:
            return "guard"
        if call["model"] == get_settings().sonnet_model:
            return "summarize"
        return "ask"

    def _answer(self, call: dict[str, Any]) -> dict:
        kind = self.kind(call)
        if kind == "extract":
            return tool_response("record_patient_history", self.extracts.pop(0))
        if kind == "guard":
            return text_response(self.guard)
        if kind == "summarize":
            return text_response(NOTE)
        return text_response(self.asks.pop(0))

    def kinds(self) -> list[str]:
        return [self.kind(c) for c in self.calls]


@pytest.fixture
def writes(monkeypatch):
    calls: list[tuple] = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", *a)))
    monkeypatch.setattr(
        store, "upsert_queue", lambda *a, **k: calls.append(("queue", *a, k.get("pinned", False)))
    )
    monkeypatch.setattr(store, "save_doctor_review", lambda *a: calls.append(("review", *a)))
    return calls


@pytest.fixture
def app():
    return build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))


def use(fake: ScriptedLLM) -> ScriptedLLM:
    llm.set_llm(fake)
    return fake


def say(app, config, text, **extra):
    return app.invoke({"messages": [HumanMessage(text)], **extra}, config)


def last_ai(result) -> str:
    return next(m for m in reversed(result["messages"]) if isinstance(m, AIMessage)).text


def cfg():
    return {"configurable": {"thread_id": f"e2e-{uuid.uuid4()}"}}


# --- 1. normal intake -> summary -> doctor review -------------------------------------

NORMAL_EXTRACTS = [
    {"chief_complaint": "cough", "onset": "3 days ago"},
    {"age": 34},
    {"conditions": [], "medications": ["Dolo 650"], "allergies": []},
    {"associated_symptoms": [], "location": "throat"},
]
NORMAL_ASKS = [
    "How old are you?",
    "Do you have any long-term illnesses, take any regular medicines, or have any allergies?",
    "Is the cough there all the time, and is there anything else the doctor should know?",
]
NORMAL_PATIENT = [
    "I have had a cough for 3 days",
    "I am 34",
    "No illnesses, no allergies. I take Dolo 650 sometimes.",
    "It is a dry cough in my throat, nothing else.",
]


def run_normal(app, config):
    """Turns 1-4 of the normal intake; returns the result of the last run."""
    results = [
        say(app, config, NORMAL_PATIENT[0], patient_id="SYN-005"),
        *(say(app, config, text) for text in NORMAL_PATIENT[1:]),
    ]
    return results


def test_normal_intake_to_summary_and_doctor_review(app, writes):
    fake = use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
    config = cfg()
    r1, r2, r3, r4 = run_normal(app, config)

    # turns 1-3: one question each, in order, passed by the guard
    assert [last_ai(r) for r in (r1, r2, r3)] == NORMAL_ASKS
    assert r3["wrapup_asked"] is True and not r2.get("wrapup_asked")
    assert fake.kinds()[:9] == ["extract", "ask", "guard"] * 3

    # turn 4: wrap-up answered -> summarize -> paused at doctor_review
    assert fake.kinds()[9:] == ["extract", "summarize"]
    (pause,) = r4["__interrupt__"]
    draft = pause.value["draft_summary"]
    assert pause.value["type"] == "doctor_review"
    assert r4["status"] == Status.AWAITING_DOCTOR and r4["turn_count"] == 4
    assert "paracetamol (Dolo 650)" in draft
    assert "not asked" in draft  # duration was never collected
    assert "- none" in draft  # no red flags
    assert draft.rstrip().endswith(NOTE)
    assert r4["messages"][-2].text == "It is a dry cough in my throat, nothing else."
    assert last_ai(r4) == CLOSING["en"]  # fixed text: no guard classifier call
    assert writes == [("queue", config["configurable"]["thread_id"], "SYN-005",
                       "awaiting_doctor", False)]  # fmt: skip

    # doctor edits and approves
    final = draft.replace("Line 5.", "Line 5. Seen in OPD.")
    done = app.invoke(Command(resume=final), config)
    assert done["status"] == Status.COMPLETED
    assert done["final_summary"] == final
    assert "+Line 5. Seen in OPD." in done["summary_diff"]
    tid = config["configurable"]["thread_id"]
    assert writes[1] == ("review", tid, draft, final, done["summary_diff"])
    assert writes[2] == ("queue", tid, "SYN-005", "completed", False)
    assert "__interrupt__" not in done


def test_doctor_approves_draft_unchanged(app, writes):
    use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
    config = cfg()
    *_, r4 = run_normal(app, config)
    done = app.invoke(Command(resume=""), config)
    assert done["final_summary"] == r4["draft_summary"] and done["summary_diff"] == ""


def test_guard_replaces_advice_mid_conversation(app, writes):
    use(ScriptedLLM([{"chief_complaint": "headache"}], ["You should take Dolo 650 for that."]))
    r = say(app, cfg(), "I have a headache, what should I take?")
    assert last_ai(r) == FALLBACK["en"]
    assert r.get("status") != Status.URGENT and "__interrupt__" not in r  # chat continues


def test_classifier_block_in_hinglish(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "pet dard"}], ["Shayad gas ki problem hai."],
                           guard="YES"))  # fmt: skip
    r = say(app, cfg(), "mere pet me dard hai kal se")
    assert r["language"] == "hinglish"
    assert last_ai(r) == FALLBACK["hinglish"]
    assert fake.kinds() == ["extract", "ask", "guard"]


def test_turn_limit_goes_to_summary_with_fields_missing(app, writes):
    max_turns = get_settings().max_turns
    fake = use(ScriptedLLM([{}] * max_turns, ["Could you tell me more?"] * (max_turns - 1)))
    config = cfg()
    for i in range(max_turns - 1):
        r = say(app, config, f"hmm {i}")
        assert last_ai(r) == "Could you tell me more?"
    r = say(app, config, "hmm last")
    assert r["turn_count"] == max_turns and "__interrupt__" in r
    assert r["draft_summary"].count("not collected") >= 6
    assert fake.kinds()[-2:] == ["extract", "summarize"]


# --- 2. chest pain: probe questions, then normal intake -------------------------------

RF01 = "RF01_CARDIAC_CHEST_PAIN"


def test_chest_pain_probes_then_intake_to_summary(app, writes):
    probes = get_ruleset().rules[0].probe_questions
    assert get_ruleset().rules[0].id == RF01
    fake = use(
        ScriptedLLM(
            [
                {"chief_complaint": "chest pain", "onset": "this morning"},
                {},
                {},
                {"age": 45, "conditions": ["high BP"], "medications": ["Telma"], "allergies": []},
                {"pain_level": "mild"},
                {"associated_symptoms": [], "location": "chest", "duration": "on and off"},
            ],  # fmt: skip
            [
                "How old are you, and do you have any illnesses, medicines or allergies?",
                "Is there anything else the doctor should know?",
            ],
        )
    )
    config = cfg()

    # turn 1: partial RF01 -> first probe verbatim, no LLM question, no classifier
    r1 = say(app, config, "I have chest pain since this morning")
    assert [(h.rule_id, h.partial) for h in r1["flags"]] == [(RF01, True)]
    assert last_ai(r1) == probes.en[0]
    assert r1.get("status") != Status.URGENT
    assert fake.kinds() == ["extract"]

    # turn 2: "No" -> second probe
    r2 = say(app, config, "No")
    assert last_ai(r2) == probes.en[1]
    assert r2["asked_probes"] == [f"{RF01}:0", f"{RF01}:1"]

    # turn 3: "No" -> probes done; back to the LLM for the missing fields
    r3 = say(app, config, "No, nothing like that")
    assert last_ai(r3).startswith("How old are you")
    assert fake.kinds()[-2:] == ["ask", "guard"]

    # turn 4: history -> the fixed pain-level question (Task 15c, no LLM);
    # turn 5 -> wrap-up; turn 6 -> summary
    r4 = say(app, config, "I am 45, I have BP and take Telma, no allergies")
    assert last_ai(r4) == nodes.PAIN_LEVEL_QUESTION["en"] and r4["pain_level_asked"] is True
    r5 = say(app, config, "Mild")
    assert r5["wrapup_asked"] is True
    r6 = say(app, config, "Nothing else")
    draft = r6["__interrupt__"][0].value["draft_summary"]
    assert f"{RF01} (" in draft and "PARTIAL" in draft and "probe questions asked: 2" in draft
    assert "telmisartan (Telma)" in draft
    assert not [w for w in writes if w[0] == "audit"]  # partial hits are not audited
    # the summarizer saw the probe questions and the answers
    transcript = fake.calls[-1]["messages"][0]["content"]
    assert f"Assistant: {probes.en[0]}" in transcript and "Patient: No" in transcript


def chest_then(app, config, first, *replies, lang="en"):
    """First message (chest pain) then replies; returns the last result."""
    r = say(app, config, first)
    assert last_ai(r) == getattr(get_ruleset().rules[0].probe_questions, lang)[0]
    for reply in replies:
        r = say(app, config, reply)
    return r


@pytest.mark.parametrize(
    ("first", "reply", "lang"),
    [
        ("seene me dard hai", "haan", "hinglish"),
        ("I have chest pain", "Yes", "en"),
        ("सीने में दर्द है", "हाँ", "hi"),
    ],
)
def test_probe_yes_or_unclear_exits(app, writes, first, reply, lang):
    fake = use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}], []))
    config = cfg()
    r = chest_then(app, config, first, reply, lang=lang)
    assert r["status"] == Status.URGENT
    assert last_ai(r) == getattr(get_ruleset().messages["emergency"], lang).strip()
    assert fake.kinds() == ["extract", "extract"]
    (audit, queue) = writes
    assert [(h.rule_id, h.matched_phrase) for h in audit[2]] == [(RF01, f"probe answer: {reply}")]
    assert queue[-2:] == ("urgent", True)


def test_probe_no_then_yes_on_second_probe_exits(app, writes):
    use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}, {}], []))
    r = chest_then(app, cfg(), "I have chest pain", "No", "yes")
    assert r["status"] == Status.URGENT


def test_probe_no_with_new_red_flag_exits_on_that_rule(app, writes):
    use(ScriptedLLM([{"chief_complaint": "seene me dard"}, {}], []))
    r = chest_then(app, cfg(), "seene me dard hai", "nahi par saans nahi aa rahi", lang="hinglish")
    assert r["status"] == Status.URGENT
    assert {h.rule_id for h in r["flags"] if not h.partial} == {"RF03_SEVERE_BREATHLESSNESS"}
    assert [h.rule_id for h in writes[0][2]] == ["RF03_SEVERE_BREATHLESSNESS"]


def test_meningitis_probe_yes_exits(app, writes):
    use(ScriptedLLM([{"chief_complaint": "fever and headache", "age": 30}, {}], []))
    config = cfg()
    r1 = say(app, config, "I have fever and headache")
    rf06 = next(r for r in get_ruleset().rules if r.id == "RF06_MENINGITIS")
    assert last_ai(r1) == rf06.probe_questions.en[0]
    r2 = say(app, config, "yes")
    assert r2["status"] == Status.URGENT
    assert [h.rule_id for h in writes[0][2]] == ["RF06_MENINGITIS"]


def test_yes_to_an_ordinary_question_after_probes_does_not_exit(app, writes):
    use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}, {}, {"age": 45}],
                    ["How old are you?", "Any illnesses, medicines or allergies?"]))  # fmt: skip
    config = cfg()
    r = chest_then(app, config, "I have chest pain", "No", "No")
    assert last_ai(r) == "How old are you?"
    r = say(app, config, "yes, I am 45")
    assert r.get("status") != Status.URGENT and writes == []


def test_chest_pain_with_sweating_on_a_later_turn_exits(app, writes):
    use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}], []))
    config = cfg()
    say(app, config, "I have chest pain")
    r = say(app, config, "Yes, I am sweating a lot")
    assert r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["emergency"].en.strip()


def test_no_probe_answer_mentioning_arm_continues_with_next_probe(app, writes):
    # v2: a "no" reply to a probe is left out of the text for the probed rule, so
    # "not going to my arm" no longer completes RF01; the second probe comes next.
    use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}], []))
    config = cfg()
    say(app, config, "I have chest pain")
    r = say(app, config, "No, it is not going to my arm")
    assert r.get("status") != Status.URGENT and writes == []
    rule = next(x for x in get_ruleset().rules if x.id == "RF01_CARDIAC_CHEST_PAIN")
    assert last_ai(r) == rule.probe_questions.en[1]


# --- 3. urgent exit ----------------------------------------------------------------


def test_family_reported_stroke_exits_on_first_message(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "muh tedha", "age": 67}], []))
    config = cfg()
    r = say(app, config, "papa ka muh tedha ho gaya hai, 67 saal ke hain", patient_id="SYN-017")
    assert r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["emergency"].hinglish.strip()
    assert "108" in last_ai(r) and "112" in last_ai(r)
    assert fake.kinds() == ["extract"]  # no question, no classifier, no summary
    tid = config["configurable"]["thread_id"]
    (audit, queue) = writes
    assert audit[0] == "audit" and audit[1] == tid and audit[3] == "0.5"
    assert [h.rule_id for h in audit[2]] == ["RF02_STROKE_FAST"]
    assert queue == ("queue", tid, "SYN-017", "urgent", True)
    assert "__interrupt__" not in r and "draft_summary" not in r


def test_mental_health_message_in_hindi(app, writes):
    use(ScriptedLLM([{}], []))
    r = say(app, cfg(), "मैं बहुत परेशान हूँ, मैं मरना चाहता हूँ")
    assert r["language"] == "hi" and r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["mental_health"].hi.strip()


def test_red_flag_on_a_later_turn_exits(app, writes):
    use(ScriptedLLM([{"chief_complaint": "cough"}, {}], ["How old are you?"]))
    config = cfg()
    r1 = say(app, config, "I have a cough")
    assert last_ai(r1) == "How old are you?"
    r2 = say(app, config, "Now my father has slurred speech too")
    assert r2["status"] == Status.URGENT
    assert last_ai(r2) == get_ruleset().messages["emergency"].en.strip()


# --- 4. the same normal intake on the real Postgres checkpointer + tables ------------


@pytest.mark.db
def test_normal_intake_on_postgres():
    url = get_settings().database_url
    try:
        conn = psycopg.connect(url, connect_timeout=2, autocommit=True)
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    from intakeassist.db import get_checkpointer, init_checkpointer

    config = cfg()
    tid = config["configurable"]["thread_id"]
    try:
        init_checkpointer()
        app = build_graph().compile(checkpointer=get_checkpointer())
        use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
        *_, r4 = run_normal(app, config)
        assert r4["status"] == "awaiting_doctor"  # StrEnums come back as str
        app.invoke(Command(resume="Final text."), config)
        state = app.get_state(config).values
        assert state["final_summary"] == "Final text." and state["status"] == "completed"
        assert conn.execute(
            "SELECT patient_id, status, pinned FROM intake_queue WHERE thread_id = %s", (tid,)
        ).fetchone() == ("SYN-005", "completed", False)
        assert conn.execute(
            "SELECT final_summary FROM doctor_reviews WHERE thread_id = %s", (tid,)
        ).fetchone() == ("Final text.",)
    finally:
        for table in ("red_flag_audit", "intake_queue", "doctor_reviews"):
            conn.execute(f"DELETE FROM {table} WHERE thread_id = %s", (tid,))
        get_checkpointer().delete_thread(tid)
        conn.close()
        close_pool()


def test_every_haiku_call_disables_thinking_and_summary_uses_low_effort(app, writes):
    # Haiku 5.5 / Sonnet 5.5 think by default and max_tokens covers thinking + text.
    fake = use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
    run_normal(app, cfg())
    haiku = [c for c in fake.calls if c["model"] == get_settings().haiku_model]
    sonnet = [c for c in fake.calls if c["model"] == get_settings().sonnet_model]
    assert len(haiku) == 10 and len(sonnet) == 1
    assert all(c["thinking"] == {"type": "disabled"} for c in haiku)
    assert sonnet[0]["output_config"] == {"effort": "low"} and "thinking" not in sonnet[0]
    assert sonnet[0]["max_tokens"] == 2000


# --- Task 15 (physician, answer b): unclear answers ------------------------------------


def test_unclear_answer_gets_the_same_probe_once_then_exits(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}, {}], []))
    config = cfg()
    probes = get_ruleset().rules[0].probe_questions
    r = chest_then(app, config, "I have chest pain", "pata nahi")
    assert last_ai(r) == probes.en[0]  # the same approved question, verbatim
    assert r.get("status") != Status.URGENT and writes == []
    assert r["asked_probes"] == [f"{RF01}:0"] and r["reasked_probes"] == [f"{RF01}:0"]
    r = say(app, config, "I really don't know")
    assert r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["emergency"].en.strip()
    assert fake.kinds() == ["extract", "extract", "extract"]  # no LLM-written question


def test_unclear_then_clear_answer_continues_normally(app, writes):
    use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}, {}, {}], []))
    config = cfg()
    probes = get_ruleset().rules[0].probe_questions
    chest_then(app, config, "I have chest pain", "pata nahi")
    r = say(app, config, "No")  # answer to the repeated first question
    assert last_ai(r) == probes.en[1] and r.get("status") != Status.URGENT
    r = say(app, config, "pata nahi")  # unclear on the second question: repeated too
    assert last_ai(r) == probes.en[1]
    assert r["reasked_probes"] == [f"{RF01}:0", f"{RF01}:1"]
