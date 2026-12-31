"""Task 15b (doctor-queue PRIORITY for headache + high BP) and 15c (pain level, RF07
hammer headache, the AI check's RF07 description). LLM mocked; no API call."""

from __future__ import annotations

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist import nodes, prompts, store
from intakeassist.graph import route_after_red_flags
from intakeassist.guard import regex_violation
from intakeassist.nodes import (
    PAIN_LEVEL_QUESTION,
    approved_texts,
    ask_followup,
    field_table,
    get_ruleset,
    red_flag_check,
    topics_to_ask,
)
from intakeassist.priority import HEADACHE_BP_PROBLEM, HEADACHE_HIGH_BP, priority_reason
from intakeassist.state import PatientHistory, Status, is_pain_complaint, missing_fields

CONFIG = {"configurable": {"thread_id": "t-15"}}


@pytest.fixture
def writes(monkeypatch):
    calls = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", a, k)))
    return calls


# --- 15b: PRIORITY ------------------------------------------------------------------------


def H(complaint="headache", symptoms=None, conditions=None, **kw):
    return PatientHistory(chief_complaint=complaint, associated_symptoms=symptoms,
                          conditions=conditions, **kw)  # fmt: skip


@pytest.mark.parametrize(
    "history",
    [
        H("headaches for a week", conditions=["high blood pressure", "thyroid problem"]),
        H("sir dard", conditions=["High BP"]),
        H("sar mein dard ho raha hai", conditions=["bp high"]),
        H("दो दिन से सिर में दर्द है", conditions=["हाई बीपी"]),
        H("knee pain", symptoms=["headache"], conditions=["hypertension"]),
    ],
)
def test_priority_for_headache_with_high_bp(history):
    assert priority_reason(history) == HEADACHE_HIGH_BP == "Headache with known high BP"


@pytest.mark.parametrize(
    "history",
    [
        H(conditions=["low BP"]),
        H(conditions=["BP normal"]),
        H(conditions=["father has high BP"]),
        H(conditions=["papa ko high BP hai"]),
        H("fever", symptoms=["no headache"], conditions=["high BP"]),
        H("sir dard nahi hai, pet dard hai", conditions=["high BP"]),
        H(conditions=[], medications=["Telma (telmisartan)"]),  # a BP medicine alone
        H("cough", conditions=["high BP"]),
        H(conditions=["thyroid problem"]),
        H(conditions=None),
    ],
)
def test_no_priority_otherwise(history):
    assert priority_reason(history) is None
    assert priority_reason(None) is None


@pytest.mark.parametrize(
    "conditions",
    [
        ["BP"],
        ["BP hai"],
        ["BP ki problem"],
        ["BP ka mareez"],
        ["blood pressure problem"],
        ["बीपी है"],
        ["बीपी की समस्या"],
        ["thyroid", "BP"],
    ],
)
def test_plain_bp_counts_with_its_own_reason(conditions):
    history = H("mujhe 3 din se sir dard hai", conditions=conditions)
    assert priority_reason(history) == HEADACHE_BP_PROBLEM == "Headache with known BP problem"


def test_high_bp_wording_wins_over_plain_bp():
    history = H("headache", conditions=["BP", "high blood pressure"])
    assert priority_reason(history) == HEADACHE_HIGH_BP


@pytest.mark.parametrize(
    "conditions",
    [
        ["low BP"],
        ["BP low rehta hai"],
        ["BP kam rehta hai"],
        ["बीपी कम रहता है"],
        ["BP normal hai"],
        ["BP checked and fine"],
        ["BP check karwaya tha, theek tha"],
        ["बीपी ठीक है"],
        ["no BP"],
        ["BP nahi hai"],
        ["बीपी नहीं है"],
        ["papa ko BP hai"],
        ["mother has BP"],
        ["BP ki dawai"],  # a BP medicine alone
        ["takes BP tablets"],
    ],
)
def test_plain_bp_exclusions(conditions):
    assert priority_reason(H("sir dard", conditions=conditions)) is None


def test_bp_medicine_in_medications_alone_does_not_count():
    history = H("sir dard", conditions=[], medications=["BP ki goli", "Telma 40"])
    assert priority_reason(history) is None


def test_plain_bp_without_headache_does_not_count():
    assert priority_reason(H("cough", conditions=["BP"])) is None


def _state(history, **kw):
    return {"messages": [HumanMessage("I have headaches")], "patient_history": history,
            "turn_count": 3, "patient_id": "SYN-016", **kw}  # fmt: skip


def test_red_flag_check_sets_priority_once_and_the_chat_goes_on(writes):
    history = H(conditions=["high blood pressure"])
    out = red_flag_check(_state(history), CONFIG)
    assert out["priority_reason"] == HEADACHE_HIGH_BP and "status" not in out
    assert writes == [("queue", ("t-15", "SYN-016", "in_progress"),
                       {"priority_reason": HEADACHE_HIGH_BP})]  # fmt: skip
    again = red_flag_check(_state(history, priority_reason=HEADACHE_HIGH_BP), CONFIG)
    assert "priority_reason" not in again and len(writes) == 1  # idempotent
    # route: not an emergency, the intake continues
    assert route_after_red_flags({**_state(history), **out}) == "ask_followup"


def test_urgent_wins_over_priority(writes):
    history = H("papa ka muh tedha ho gaya, sir dard bhi", conditions=["high BP"])
    state = _state(history, messages=[HumanMessage("papa ka muh tedha ho gaya")])
    out = red_flag_check(state, CONFIG)
    assert out["status"] == Status.URGENT and "priority_reason" not in out


def test_onset_is_asked_before_the_summary_for_headache_with_high_bp():
    history = H(age=44, conditions=["high BP"], medications=[], allergies=[])
    assert "onset" in missing_fields(history)
    assert topics_to_ask({"patient_history": history})[0] == "onset"
    state = {**_state(history), "priority_reason": HEADACHE_HIGH_BP, "wrapup_asked": True}
    assert route_after_red_flags(state) == "ask_followup"  # never summarize without onset


# --- 15c: pain level ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("complaint", "pain"),
    [("knee pain", True), ("headaches", True), ("my back hurts", True), ("sore throat", True),
     ("kamar mein dard", True), ("पेट में दर्द", True), ("cough", False), ("fever", False),
     ("bukhar hai", False), (None, False)],
)  # fmt: skip
def test_pain_level_required_only_for_pain(complaint, pain):
    assert is_pain_complaint(complaint) is pain
    history = PatientHistory(chief_complaint=complaint, onset="2 days ago", age=30,
                             conditions=[], medications=[], allergies=[])  # fmt: skip
    assert ("pain_level" in missing_fields(history)) is pain


@pytest.mark.parametrize("lang", ["en", "hi", "hinglish"])
def test_pain_question_is_the_fixed_text_once_no_llm(fake_llm, lang):
    history = PatientHistory(chief_complaint="kamar dard", onset="3 days ago", age=34,
                             conditions=[], medications=[], allergies=[])  # fmt: skip
    out = ask_followup({"patient_history": history, "language": lang})
    assert out["messages"][0].content == PAIN_LEVEL_QUESTION[lang]
    assert out["pain_level_asked"] is True and fake_llm.calls == []
    assert PAIN_LEVEL_QUESTION[lang] in approved_texts()  # output_guard lets it through


def test_pain_question_texts_are_the_approved_wording():
    assert PAIN_LEVEL_QUESTION == {
        "en": "How bad is the pain: mild, moderate, or so bad that you can't sleep or do "
        "your daily work?",
        "hi": "दर्द कितना है: हल्का, मध्यम, या इतना तेज़ कि नींद या रोज़ का काम नहीं हो पा रहा?",
        "hinglish": "Dard kitna hai: halka, medium, ya itna zyada ki neend ya roz ka kaam "
        "nahi ho pa raha?",
    }
    for text in PAIN_LEVEL_QUESTION.values():
        assert regex_violation(text) is None


def test_not_asked_when_already_said():
    history = PatientHistory(chief_complaint="kamar dard", onset="3 days ago", age=34,
                             conditions=[], medications=[], allergies=[],
                             pain_level="so bad I can't bend")  # fmt: skip
    assert "pain_level" not in missing_fields(history)


def test_unclear_answer_is_stored_as_not_known_and_never_asked_again(fake_llm):
    fake_llm.queue({"content": [{"type": "tool_use", "id": "t", "name": "record_patient_history",
                                 "input": {}}], "stop_reason": "tool_use"})  # fmt: skip
    history = PatientHistory(chief_complaint="kamar dard", onset="3 days ago", age=34,
                             conditions=[], medications=[], allergies=[])  # fmt: skip
    messages = [AIMessage(PAIN_LEVEL_QUESTION["hinglish"]), HumanMessage("pata nahi")]
    state = {"messages": messages, "patient_history": history, "pain_level_asked": True,
             "turn_count": 4}  # fmt: skip
    out = nodes.extract(state)
    assert out["patient_history"].pain_level == "not known"
    assert "pain_level" not in out["missing_fields"]


def test_pain_level_shows_as_the_patients_report_and_never_triggers_a_rule(writes):
    history = PatientHistory(chief_complaint="kamar dard", pain_level="mar gaya dard se")
    assert "| Pain level (patient's own report) | mar gaya dard se |" in field_table(history)
    assert "Pain level" not in field_table(PatientHistory(chief_complaint="cough"))
    state = {"messages": [HumanMessage("kamar dard hai")], "patient_history": history,
             "turn_count": 2}  # fmt: skip
    assert red_flag_check(state, CONFIG)["flags"] == []


def test_pain_question_comes_after_the_safety_questions(fake_llm):
    rf01 = next(r for r in get_ruleset().rules if r.id == "RF01_CARDIAC_CHEST_PAIN")
    history = PatientHistory(chief_complaint="chest pain", onset="today", age=50, conditions=[],
                             medications=[], allergies=[], vaccinations=[])  # fmt: skip
    from intakeassist.state import RedFlagHit

    hit = RedFlagHit(rule_id=rf01.id, rule_name="x", matched_phrase="chest pain",
                     message_key="emergency", turn=1, partial=True)  # fmt: skip
    out = ask_followup({"patient_history": history, "flags": [hit], "language": "en"})
    assert out["messages"][0].content == rf01.probe_questions.en[0]
    done = {"patient_history": history, "flags": [hit], "language": "en",
            "asked_probes": [f"{rf01.id}:0", f"{rf01.id}:1"]}  # fmt: skip
    assert ask_followup(done)["messages"][0].content == PAIN_LEVEL_QUESTION["en"]


# --- 15c: RF07 hammer headache --------------------------------------------------------------


def _fires(text):
    state = {"messages": [HumanMessage(text)], "turn_count": 1}
    return {h.rule_id for h in red_flag_check(state, CONFIG)["flags"] if not h.partial}


@pytest.mark.parametrize(
    "text",
    [
        "अचानक सिर में ऐसा दर्द उठा जैसे किसी ने हथौड़ा मार दिया हो",  # the v3 miss
        "Suddenly I got a headache, like someone hit me with a hammer",
        "achanak sir me dard hua jaise kisi ne hathoda mara ho",
    ],
)
def test_rf07_sudden_hammer_headache_fires(text, writes):
    assert "RF07_SUBARACHNOID_HAEMORRHAGE" in _fires(text)


@pytest.mark.parametrize(
    "text",
    [
        "I have a hammering headache since morning",
        "The headache came on suddenly and it's hammering",
        "sir dard hai, jaise hathoda chal raha ho",  # no sudden onset
        "achanak sir dard shuru hua",  # no hammer
        "my son was hit with a hammer on his hand",  # no headache
    ],
)
def test_rf07_ordinary_hammering_headache_does_not_fire(text, writes):
    assert "RF07_SUBARACHNOID_HAEMORRHAGE" not in _fires(text)


def test_rf07_description_and_rules_version():
    assert prompts.RULE_DESCRIPTIONS["RF07_SUBARACHNOID_HAEMORRHAGE"] == (
        "A headache the patient describes as the worst of their life, or unlike any "
        "headache they have ever had, or a sudden headache that felt like being hit with "
        "a hammer. A sudden or severe headache alone does not count."
    )
    assert "dard se mar gaya" in prompts.RED_FLAG_CHECK_SYSTEM  # prompt unchanged
    assert get_ruleset().version == "0.5"


def test_queue_badge_and_reason_in_the_ui_helpers():
    from intakeassist.ui import style

    item = {"pinned": False, "status": "in_progress", "priority_reason": HEADACHE_HIGH_BP}
    assert style.case_kind(item, None) == "priority"
    assert style.KIND_BADGES["priority"] == ("PRIORITY", "violet")
    assert style.case_kind({**item, "pinned": True, "status": "urgent"}, None) == "urgent"
    sess = {"priority_reason": "r", "asked_probes": [], "flags": []}
    assert style.case_kind({"pinned": False, "status": "x"}, sess) == "priority"
