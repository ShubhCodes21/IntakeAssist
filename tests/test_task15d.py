"""Physician answer B (31 Dec 2026): breathlessness ONLY on stairs / climbing / fast
walking finishes the intake and is PRIORITY for the doctor ("Breathlessness on
exertion"), not 108/112. The RF03 rule in rules.yaml is unchanged; only its AI-check
description is narrowed."""

from __future__ import annotations

import pytest
from langchain_core.messages import HumanMessage

from intakeassist import prompts, store
from intakeassist.nodes import get_ruleset, red_flag_check
from intakeassist.priority import (
    BREATHLESS_ON_EXERTION,
    HEADACHE_BP_PROBLEM,
    combine_reasons,
    priority_reason,
)
from intakeassist.state import PatientHistory, Status

CONFIG = {"configurable": {"thread_id": "t-15d"}}


@pytest.fixture
def writes(monkeypatch):
    calls = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", a, k)))
    return calls


def H(complaint, symptoms=None, **kw):
    return PatientHistory(chief_complaint=complaint, associated_symptoms=symptoms, **kw)


# --- the RF03 description --------------------------------------------------------------


def test_rf03_description_has_the_approved_last_sentences():
    text = prompts.RULE_DESCRIPTIONS["RF03_SEVERE_BREATHLESSNESS"]
    assert text.endswith(
        'Ordinary breathlessness ("saans phoolti hai") alone does not count, and neither '
        "does breathlessness only on exertion such as climbing stairs or walking fast. "
        "Breathlessness at rest, while talking, or after only a few steps on flat ground "
        "does count."
    )
    assert text.startswith("Severe difficulty breathing: cannot breathe, gasping")


def test_rf03_in_rules_yaml_is_unchanged():
    rule = next(r for r in get_ruleset().rules if r.id == "RF03_SEVERE_BREATHLESSNESS")
    assert get_ruleset().version == "0.5"
    assert rule.probe_questions is None


# --- the reason ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "history",
    [
        H("saans lene me takleef seedhi chadhte waqt"),
        H("tez chalne pe saans lene me dikkat hoti hai"),
        H("sans phoolti hai sidhi chadhne pe"),
        H("cough", ["shortness of breath on climbing stairs"]),
        H("breathless when I walk fast"),
        H("I get short of breath going up the stairs"),
        H("सीढ़ियाँ चढ़ते समय सांस फूलती है"),
        H("तेज़ चलने पर साँस फूलती है"),
    ],
)
def test_breathlessness_on_exertion_is_priority(history):
    assert priority_reason(history) == BREATHLESS_ON_EXERTION == "Breathlessness on exertion"


@pytest.mark.parametrize(
    "history",
    [
        H("saans phoolti hai"),  # no exertion named
        H("knee pain on stairs"),  # exertion, no breathlessness
        H("no breathlessness on stairs"),
        H("seedhi chadhne pe saans nahi phoolti"),
        H("सीढ़ी चढ़ने पर सांस नहीं फूलती"),
        H("cough", ["my brother gets breathless on stairs"]),  # a relative who isn't the patient
        H("cough", None, denied_symptoms=["breathlessness on climbing stairs"]),
    ],
)
def test_not_priority(history):
    assert priority_reason(history) is None


def test_both_reasons_are_shown():
    history = H("sir dard", ["seedhi chadhne pe saans phoolti hai"], conditions=["BP"])
    assert priority_reason(history) == f"{HEADACHE_BP_PROBLEM}; {BREATHLESS_ON_EXERTION}"


def test_combine_keeps_old_reasons_and_adds_new_once():
    assert combine_reasons(None, []) is None
    assert combine_reasons("A", []) == "A"
    assert combine_reasons("A", ["B", "A"]) == "A; B"
    assert combine_reasons("A; B", ["B"]) == "A; B"


# --- red_flag_check -----------------------------------------------------------------


def _state(history, text="seedhi chadhte waqt saans phoolti hai", **kw):
    return {"messages": [HumanMessage(text)], "patient_history": history, "turn_count": 2,
            "patient_id": "SYN-009", **kw}  # fmt: skip


def test_red_flag_check_sets_exertion_priority_and_the_chat_goes_on(writes, fake_llm):
    fake_llm.suspect()  # the AI check finds nothing
    out = red_flag_check(_state(H("seedhi chadhte waqt saans phoolti hai")), CONFIG)
    assert out["priority_reason"] == BREATHLESS_ON_EXERTION and "status" not in out
    queue = [w for w in writes if w[0] == "queue"]
    assert queue == [("queue", ("t-15d", "SYN-009", Status.IN_PROGRESS.value),
                      {"priority_reason": BREATHLESS_ON_EXERTION})]  # fmt: skip


def test_a_second_reason_is_added_later_and_old_one_kept(writes, fake_llm):
    fake_llm.suspect()
    history = H("sir dard", ["seedhi chadhne pe saans phoolti hai"], conditions=["BP"])
    out = red_flag_check(_state(history, priority_reason=HEADACHE_BP_PROBLEM), CONFIG)
    both = f"{HEADACHE_BP_PROBLEM}; {BREATHLESS_ON_EXERTION}"
    assert out["priority_reason"] == both
    assert writes[-1][2] == {"priority_reason": both}


def test_same_reasons_are_not_written_again(writes, fake_llm):
    fake_llm.suspect()
    history = H("seedhi chadhte waqt saans phoolti hai")
    out = red_flag_check(_state(history, priority_reason=BREATHLESS_ON_EXERTION), CONFIG)
    assert "priority_reason" not in out
    assert not [w for w in writes if w[0] == "queue"]


def test_urgent_wins_over_exertion_priority(writes):
    history = H("seedhi chadhne pe saans phoolti hai, baithe baithe bhi saans nahi aa rahi")
    text = "do kadam chalne pe hi saans ukhad jaati hai, baithe baithe bhi saans nahi aa rahi"
    out = red_flag_check(_state(history, text=text), CONFIG)
    assert out["status"] == Status.URGENT and "priority_reason" not in out


# --- relatives (Shubh, 31 Dec 2026): a relative typed for IS the patient ---------------


@pytest.mark.parametrize(
    ("history", "first"),
    [
        # exertion, typed by a family member
        (H("papa ki saans seedhi chadhne pe phoolti hai"), ""),
        (H("my mother gets breathless on stairs"), ""),
        (H("पापा की सांस सीढ़ी चढ़ने पर फूलती है"), ""),
        (H("breathless on climbing", ["father gets short of breath on stairs"]),
         "my father is breathless when he climbs stairs"),
    ],
)  # fmt: skip
def test_exertion_typed_by_a_relative_is_priority(history, first):
    assert priority_reason(history, first) == BREATHLESS_ON_EXERTION


@pytest.mark.parametrize(
    ("history", "first", "reason"),
    [
        (H("mummy ko sir dard hai", conditions=["unhe BP hai"]), "", HEADACHE_BP_PROBLEM),
        (H("mummy ko sir dard hai", conditions=["mummy ko BP hai"]), "", HEADACHE_BP_PROBLEM),
        (H("headache", conditions=["mother has high BP"]),
         "my mother has a headache since 2 days", "Headache with known high BP"),
        (H("माँ को सिर में दर्द है", conditions=["माँ को बीपी है"]), "", HEADACHE_BP_PROBLEM),
        (H("my father has a headache", conditions=["dad has BP"]), "", HEADACHE_BP_PROBLEM),
    ],
)  # fmt: skip
def test_bp_of_the_relative_who_is_the_patient_counts(history, first, reason):
    assert priority_reason(history, first) == reason


@pytest.mark.parametrize(
    ("history", "first"),
    [
        (H("sir dard", conditions=["mere bhai ko BP hai"]), "mujhe sir dard hai"),
        (H("headache", conditions=["my brother has high BP"]), "I have a headache"),
        (H("सिर दर्द", conditions=["मेरे भाई को बीपी है"]), "मुझे सिर दर्द है"),
        (H("mummy ko sir dard hai", conditions=["papa ko BP hai"]), ""),  # someone else
        (H("khansi", ["bhai ki saans seedhi chadhne pe phoolti hai"]), "mujhe khansi hai"),
        (H("cough", ["my sister gets breathless on stairs"]), "I have a cough"),
        (H("खांसी", ["बहन की सांस सीढ़ी चढ़ने पर फूलती है"]), "मुझे खांसी है"),
    ],
)  # fmt: skip
def test_a_relative_who_is_not_the_patient_is_excluded(history, first):
    assert priority_reason(history, first) is None


def test_relative_words_match_whole_words_only():
    # "मांसपेशी" (muscle) must not read as "मां" (mother); "beta-blocker" style words aside.
    history = H("सिर दर्द", conditions=["मांसपेशी की समस्या, बीपी"])
    assert priority_reason(history) == HEADACHE_BP_PROBLEM


def test_red_flag_check_uses_the_first_message_to_find_the_patient(writes, fake_llm):
    fake_llm.suspect()
    history = H("headache", conditions=["father has high BP"])
    state = {"messages": [HumanMessage("my father has a headache since yesterday")],
             "patient_history": history, "turn_count": 2, "patient_id": "SYN-019"}  # fmt: skip
    assert red_flag_check(state, CONFIG)["priority_reason"] == "Headache with known high BP"
