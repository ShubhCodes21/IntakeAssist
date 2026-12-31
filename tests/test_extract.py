"""extract node: Haiku is mocked."""

import pytest
from conftest import tool_response
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist.nodes import EXTRACT_TOOL, extract, merge_history
from intakeassist.prompts import EXTRACT_SYSTEM
from intakeassist.state import PatientHistory

TOOL = EXTRACT_TOOL["name"]


# --- merge rules ---------------------------------------------------------------


def test_new_values_fill_empty_history():
    h = merge_history(None, {"age": 34, "chief_complaint": "bukhar", "onset": "2 days ago"})
    assert (h.age, h.chief_complaint, h.onset) == (34, "bukhar", "2 days ago")


def test_never_overwrite_filled_with_empty():
    old = PatientHistory(age=34, onset="2 days ago", allergies=["penicillin"])
    h = merge_history(old, {"onset": "  ", "age": None, "allergies": []})
    assert h.onset == "2 days ago" and h.age == 34
    assert h.allergies == ["penicillin"]  # a later "none" doesn't wipe a known allergy


def test_correction_replaces_text_and_age():
    old = PatientHistory(age=43, onset="2 days ago")
    h = merge_history(old, {"age": 34, "onset": "3 days ago"})
    assert (h.age, h.onset) == (34, "3 days ago")


@pytest.mark.parametrize("field", ["conditions", "associated_symptoms", "vaccinations"])
def test_replace_fields_take_the_latest_non_empty_extraction(field):
    old = PatientHistory(**{field: ["diabetes", "x"]})
    h = merge_history(old, {field: ["diabetes (sugar)", "Diabetes (Sugar)"]})
    assert getattr(h, field) == ["diabetes (sugar)"]  # replaced, deduped within


@pytest.mark.parametrize("field", ["conditions", "associated_symptoms", "vaccinations"])
def test_replace_fields_keep_old_list_when_new_is_empty_or_missing(field):
    old = PatientHistory(**{field: ["flu vaccine"]})
    assert getattr(merge_history(old, {field: []}), field) == ["flu vaccine"]
    assert getattr(merge_history(old, {}), field) == ["flu vaccine"]


def test_allergies_and_medications_keep_the_union():
    old = PatientHistory(allergies=["dust"], medications=["metformin (Glycomet)"])
    h = merge_history(old, {"allergies": ["Dust", "penicillin"], "medications": ["Telma"]})
    assert h.allergies == ["dust", "penicillin"]
    assert h.medications == ["metformin (Glycomet)", "telmisartan (Telma)"]


def test_none_answer_becomes_empty_list():
    h = merge_history(PatientHistory(), {"allergies": [], "conditions": []})
    assert h.allergies == [] and h.conditions == []
    assert h.medications is None  # not mentioned -> still not asked


def test_invalid_age_is_ignored():
    for bad in (-1, 130, "abc", True):
        assert merge_history(PatientHistory(age=30), {"age": bad}).age == 30
    assert merge_history(None, {"age": "45"}).age == 45
    assert merge_history(None, {"age": 0}).age == 0


def test_medications_stored_as_generic_with_brand_unknown_kept():
    h = merge_history(
        None, {"medications": ["Dolo 650", "Glycomet", "paracetamol", "sugar ki goli"]}
    )
    assert h.medications == ["paracetamol (Dolo 650)", "metformin (Glycomet)", "sugar ki goli"]


def test_generic_said_as_itself_stays_plain():
    h = merge_history(None, {"medications": ["Metformin"]})
    assert h.medications == ["Metformin"]


def test_same_medicine_by_brand_and_generic_once():
    h = merge_history(PatientHistory(medications=["paracetamol"]), {"medications": ["Crocin"]})
    assert h.medications == ["paracetamol"]
    h = merge_history(
        PatientHistory(medications=["paracetamol (Dolo 650)"]),
        {"medications": ["Dolo", "dolo 650"]},
    )
    assert h.medications == ["paracetamol (Dolo 650)"]


def test_non_list_value_for_list_field_ignored():
    h = merge_history(PatientHistory(allergies=["dust"]), {"allergies": "none"})
    assert h.allergies == ["dust"]


# --- the node --------------------------------------------------------------------


def _state(**extra):
    return {
        "messages": [
            HumanMessage("mujhe 2 din se bukhar hai"),
            AIMessage("Aapki umar kitni hai?"),
            HumanMessage("34, koi allergy nahi"),
        ],
        "turn_count": 1,
        **extra,
    }


def test_node_calls_haiku_with_forced_tool(fake_llm):
    fake_llm.queue(tool_response(TOOL, {"age": 34, "chief_complaint": "bukhar"}))
    extract(_state())
    call = fake_llm.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert call["system"] == EXTRACT_SYSTEM
    assert call["tool_choice"] == {"type": "tool", "name": TOOL}
    user = call["messages"][0]["content"]
    assert "Patient: mujhe 2 din se bukhar hai" in user
    assert "Assistant: Aapki umar kitni hai?" in user
    assert user.startswith("<conversation>")


def test_node_updates_history_missing_fields_and_turn(fake_llm):
    fake_llm.queue(
        tool_response(
            TOOL,
            {"age": 34, "chief_complaint": "bukhar", "onset": "2 days ago", "allergies": []},
        )
    )
    out = extract(_state())
    h = out["patient_history"]
    assert (h.age, h.allergies) == (34, [])
    assert out["missing_fields"] == ["conditions", "medications"]
    assert out["turn_count"] == 2


def test_node_asks_vaccines_for_50_plus(fake_llm):
    fake_llm.queue(tool_response(TOOL, {"age": 62}))
    out = extract(_state())
    assert "vaccinations" in out["missing_fields"]


def test_node_without_tool_call_keeps_history_and_counts_turn(fake_llm):
    fake_llm.queue({"content": [{"type": "text", "text": "?"}]})
    old = PatientHistory(age=34)
    out = extract(_state(patient_history=old))
    assert out["patient_history"] == old
    assert out["turn_count"] == 2


# --- v4-regression: "none" written as a list item -----------------------------------


@pytest.mark.parametrize("entry", ["none", "None", "[]", "nil", "-", "N/A", "none reported"])
def test_none_like_list_entries_mean_an_empty_list(entry):
    from intakeassist.nodes import merge_history

    h = merge_history(None, {"conditions": [entry], "allergies": [entry]})
    assert h.conditions == [] and h.allergies == []


def test_none_like_entry_next_to_a_real_item_is_dropped_and_not_known_is_kept():
    from intakeassist.nodes import merge_history

    h = merge_history(None, {"conditions": ["diabetes", "none"], "allergies": ["not known"]})
    assert h.conditions == ["diabetes"] and h.allergies == ["not known"]
