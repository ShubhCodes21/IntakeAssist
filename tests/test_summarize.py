"""summarize: Python field table + Sonnet note (mocked)."""

import pytest
from conftest import text_response
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist import store
from intakeassist.nodes import CLOSING, approved_texts, field_table, flags_text, summarize
from intakeassist.prompts import SUMMARY_SYSTEM
from intakeassist.state import PatientHistory, RedFlagHit, Status

CONFIG = {"configurable": {"thread_id": "t-1"}}
NOTE = "\n".join(f"Line {i}." for i in range(1, 6))


@pytest.fixture
def queue_writes(monkeypatch):
    calls = []
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append((a, k)))
    return calls


def test_table_marks_not_collected_not_asked_and_none():
    h = PatientHistory(age=34, chief_complaint="bukhar", medications=[], allergies=["dust"])
    table = field_table(h)
    assert "| Age | 34 |" in table
    assert "| Chief complaint | bukhar |" in table
    assert "| Onset | not collected |" in table  # required, missing
    assert "| Duration | not asked |" in table  # optional, missing
    assert "| Other symptoms | not asked |" in table
    assert "| Current medicines | none reported |" in table
    assert "| Allergies | dust |" in table
    assert "Vaccinations" not in table  # under 50


def test_table_shows_vaccinations_for_50_plus():
    assert "| Vaccinations | not collected |" in field_table(PatientHistory(age=55))
    assert "| Vaccinations | flu, tetanus |" in field_table(
        PatientHistory(age=55, vaccinations=["flu", "tetanus"])
    )


def test_table_escapes_pipes():
    assert "| Location | knee / ankle |" in field_table(PatientHistory(location="knee | ankle"))


def test_flags_text():
    full = RedFlagHit(
        rule_id="RF02_STROKE_FAST", rule_name="Possible stroke", matched_phrase="muh tedha",
        message_key="emergency", turn=1,
    )  # fmt: skip
    partial = RedFlagHit(
        rule_id="RF06_MENINGITIS", rule_name="Possible meningitis", matched_phrase="bukhar",
        message_key="emergency", turn=2, partial=True,
    )  # fmt: skip
    text = flags_text([full, partial], ["RF06_MENINGITIS:0", "RF06_MENINGITIS:1"])
    assert 'RF02_STROKE_FAST (Possible stroke): FULL match on "muh tedha" (turn 1)' in text
    assert "RF06_MENINGITIS" in text and "PARTIAL" in text
    assert "probe questions asked: 2" in text
    assert flags_text([], []) == "- none"


def test_node_calls_sonnet_and_builds_draft(fake_llm, queue_writes):
    fake_llm.queue(text_response(NOTE + "\n\n"))
    state = {
        "messages": [HumanMessage("mujhe 2 din se bukhar hai"), AIMessage("Umar?")],
        "patient_history": PatientHistory(age=34, chief_complaint="bukhar"),
        "patient_id": "SYN-007",
        "language": "hinglish",
        "turn_count": 4,
    }
    out = summarize(state, CONFIG)
    call = fake_llm.calls[0]
    assert call["model"] == "claude-sonnet-5-5"
    assert call["system"] == SUMMARY_SYSTEM
    user = call["messages"][0]["content"]
    assert '"chief_complaint": "bukhar"' in user
    assert "Patient: mujhe 2 din se bukhar hai" in user
    assert "<flags>\n- none\n</flags>" in user

    draft = out["draft_summary"]
    assert draft.startswith("Intake summary (draft for doctor review)\n")
    assert "Patient: SYN-007 | Language: hinglish | Turns: 4" in draft
    assert "| Age | 34 |" in draft
    assert "Red flags:\n- none" in draft
    assert draft.endswith("Note:\n" + NOTE)
    assert out["status"] == Status.AWAITING_DOCTOR
    assert queue_writes == [(("t-1", "SYN-007", "awaiting_doctor"), {})]


def test_node_with_empty_history(fake_llm, queue_writes):
    fake_llm.queue(text_response(""))
    out = summarize({}, CONFIG)
    assert "| Age | not collected |" in out["draft_summary"]
    assert out["draft_summary"].endswith("Note:\n(no note generated)")


# --- closing message (approved by Shubh, 30 Dec 2026) -----------------------------

APPROVED_CLOSING = {
    "en": "Thank you. Your details have been sent to the doctor. Please wait to be called "
    "for your consultation.",
    "hi": "धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।",
    "hinglish": "Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka "
    "intezaar karein.",
}


def test_closing_text_is_exactly_the_approved_text():
    assert CLOSING == APPROVED_CLOSING
    assert set(CLOSING.values()) <= approved_texts()


@pytest.mark.parametrize("lang", ["en", "hi", "hinglish", None])
def test_node_sends_closing_message_in_patient_language(fake_llm, queue_writes, lang):
    fake_llm.queue(text_response(NOTE))
    state = {"messages": [HumanMessage("x")], "patient_history": PatientHistory()}
    if lang:
        state["language"] = lang
    out = summarize(state, CONFIG)
    (msg,) = out["messages"]
    assert isinstance(msg, AIMessage) and msg.id
    assert msg.content == CLOSING[lang or "en"]
    # the closing message is not part of what Sonnet summarised
    assert "Thank you" not in fake_llm.calls[0]["messages"][0]["content"]


def test_summary_prompt_limits_denials_to_explicit_ones():
    assert "Only say a symptom was denied if the patient explicitly said" in SUMMARY_SYSTEM
    assert '"Nothing else" is not a denial of specific symptoms.' in SUMMARY_SYSTEM


# --- Task 15 (physician's 2/5 on the headache summary) ----------------------------------


def test_note_opens_with_complaint_site_duration_and_all_conditions():
    first = SUMMARY_SYSTEM.split("1. ", 1)[1].split("\n2. ", 1)[0]
    assert "main complaint with its site and duration, together with ALL known" in first
    assert ('"Headache in the frontal and temporal region for 1 week, in a patient with '
            'known high BP and thyroid disease."') in first  # fmt: skip
    assert '"no known long-term conditions"' in first
    assert "if they did not know or it was not collected, say so" in first


def test_site_terms_only_when_they_match_and_no_suspected_diagnosis():
    assert "use an anatomical term only when it directly matches the patient's words" in (
        SUMMARY_SYSTEM
    )
    assert '"front and temples" = "frontal and temporal"' in SUMMARY_SYSTEM
    assert "Never name a suspected diagnosis" in SUMMARY_SYSTEM
    assert "never say what a condition could lead to" in SUMMARY_SYSTEM
    assert "Write exactly 5 lines" in SUMMARY_SYSTEM  # the node still expects 5 lines
