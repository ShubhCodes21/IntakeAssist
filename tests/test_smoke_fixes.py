"""Fixes after smoke test smoke1 (Shubh, 31 Dec 2026): denied symptoms shown in the
"Other symptoms" row and never given to match_rules(); "sir me dard" is a headache;
the summary never adds a qualifier ("high") the patient did not give."""

from __future__ import annotations

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist import nodes, prompts, store
from intakeassist.nodes import EXTRACT_TOOL, field_table, get_ruleset, merge_history, red_flag_check
from intakeassist.priority import priority_reason
from intakeassist.rule_engine import match_rules
from intakeassist.state import PatientHistory

CONFIG = {"configurable": {"thread_id": "t-smoke"}}


@pytest.fixture
def writes(monkeypatch):
    calls = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", a, k)))
    return calls


# --- prompts -------------------------------------------------------------------------


def test_summary_prompt_forbids_added_qualifiers():
    assert (
        'Never add a qualifier the patient did not give (for example, write "BP problem", '
        'not "high BP", if they only said "BP").'
    ) in " ".join(prompts.SUMMARY_SYSTEM.split())


def test_extract_prompt_keeps_sir_in_a_headache_complaint():
    text = " ".join(prompts.EXTRACT_SYSTEM.split())
    assert '"Sir me dard", "sir dard", "sar dard" mean headache' in text
    assert "only when it isn't part of the complaint" in text


def test_extract_prompt_and_tool_have_denied_symptoms():
    assert "- denied_symptoms: symptoms the patient explicitly said they do NOT have" in (
        prompts.EXTRACT_SYSTEM
    )
    assert EXTRACT_TOOL["input_schema"]["properties"]["denied_symptoms"]["type"] == "array"


# --- storing denied symptoms -----------------------------------------------------------


def test_denied_symptoms_are_unioned_and_kept_out_of_associated():
    h = merge_history(None, {"denied_symptoms": ["dizziness", "vomiting"]})
    h = merge_history(h, {"denied_symptoms": ["Vomiting", "breathing trouble"]})
    assert h.denied_symptoms == ["dizziness", "vomiting", "breathing trouble"]
    assert h.associated_symptoms is None


def test_extract_stores_denied_symptoms(fake_llm):
    fake_llm.queue({"content": [{"type": "tool_use", "id": "t", "name": "record_patient_history",
                                 "input": {"chief_complaint": "sir me dard",
                                           "denied_symptoms": ["dizziness", "vomiting"]}}],
                    "stop_reason": "tool_use"})  # fmt: skip
    messages = [AIMessage("Aur koi takleef?"), HumanMessage("chakkar ya ulti nahi hai")]
    out = nodes.extract({"messages": messages, "turn_count": 3})
    assert out["patient_history"].denied_symptoms == ["dizziness", "vomiting"]
    assert out["patient_history"].chief_complaint == "sir me dard"


# --- the "Other symptoms" row ----------------------------------------------------------


@pytest.mark.parametrize(
    ("associated", "denied", "row"),
    [
        (None, ["dizziness", "vomiting", "breathing trouble"],
         "denied: dizziness, vomiting, breathing trouble"),
        (["nausea"], ["vomiting"], "nausea; denied: vomiting"),
        (["nausea"], None, "nausea"),
        ([], None, "none reported"),
        ([], ["fever"], "denied: fever"),
        (None, None, "not asked"),
        (None, [], "not asked"),
    ],
)  # fmt: skip
def test_other_symptoms_row(associated, denied, row):
    h = PatientHistory(chief_complaint="sir me dard", associated_symptoms=associated,
                       denied_symptoms=denied)  # fmt: skip
    assert f"| Other symptoms | {row} |" in field_table(h)
    assert "Denied" not in field_table(h)  # no row of its own


# --- denied symptoms never reach match_rules() as present -------------------------------

DANGEROUS = ["seene me dard", "chest pain", "pain going to the jaw", "fainting",
             "throat swelling", "worst headache of my life"]  # fmt: skip


def test_denied_symptoms_never_reach_match_rules():
    ruleset = get_ruleset()
    denied = PatientHistory(chief_complaint="cough", denied_symptoms=DANGEROUS)
    assert match_rules("khansi hai", denied, ruleset, 3) == []
    # control: the same words as present symptoms do reach the engine
    present = PatientHistory(chief_complaint="cough", associated_symptoms=DANGEROUS)
    assert match_rules("khansi hai", present, ruleset, 3) != []


def test_red_flag_check_ignores_denied_symptoms(writes):
    history = PatientHistory(chief_complaint="cough", denied_symptoms=DANGEROUS)
    state = {"messages": [HumanMessage("khansi hai")], "patient_history": history,
             "turn_count": 3}  # fmt: skip
    assert red_flag_check(state, CONFIG)["flags"] == []


def test_a_denied_headache_never_sets_priority():
    history = PatientHistory(chief_complaint="cough", denied_symptoms=["headache"],
                             conditions=["high BP"])  # fmt: skip
    assert priority_reason(history) is None
