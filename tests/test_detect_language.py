"""detect_language: heuristic only, no LLM."""

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist.language import classify_language
from intakeassist.nodes import detect_language
from intakeassist.state import Language

EN, HI, HINGLISH = Language.EN, Language.HI, Language.HINGLISH


@pytest.mark.parametrize(
    "text",
    [
        "I have had a fever and cough for three days",
        "My father's face is drooping on one side",
        "No allergies that I know of",
        "I take Dolo 650 twice a day",
        "My pet dog is fine, I have stomach pain since morning",  # one collision word
        "Yes sir, the pain started yesterday",
    ],
)
def test_english(text):
    assert classify_language(text) == EN


@pytest.mark.parametrize(
    "text",
    [
        "मुझे तीन दिन से बुखार है",
        "सीने में दर्द हो रहा है",
        "मुझे fever है और सिर में दर्द",  # mostly Devanagari with an English word
        "मेरी उम्र 45 साल है",
    ],
)
def test_hindi(text):
    assert classify_language(text) == HI


@pytest.mark.parametrize(
    "text",
    [
        "mujhe 3 din se bukhar hai",
        "seene me dard ho raha hai",
        "Sir dard aur ulti",
        "haan ji",
        "BP ki dawai leta hoon",
        "papa ka muh tedha ho gaya hai",
        "fever hai kal se",  # code-mixed, 3 list words
    ],
)
def test_hinglish(text):
    assert classify_language(text) == HINGLISH


def test_little_english_in_long_devanagari_is_hindi_and_vice_versa():
    assert classify_language("मुझे कल रात से तेज़ बुखार है, BP") == HI
    assert classify_language("I went to the hospital and they wrote बुखार on the slip") == EN


@pytest.mark.parametrize("text", ["ok", "50", "Dolo 650", "no", "yes please", "haan", "👍"])
def test_too_short_keeps_previous(text):
    assert classify_language(text, previous=HINGLISH) == HINGLISH
    assert classify_language(text, previous=HI) == HI


def test_single_hindi_word_in_english_sentence_stays_english():
    # Known limit of the >= 2 words rule: one Hindi word is not enough.
    assert classify_language("fever hai since yesterday") == EN


def test_too_short_without_previous_defaults_to_english():
    assert classify_language("ok") == EN


def test_long_english_switches_from_previous():
    assert classify_language("I am feeling much better since yesterday", previous=HI) == EN


# --- the node ----------------------------------------------------------------


def test_node_uses_latest_patient_message_not_bot_message():
    state = {
        "messages": [
            HumanMessage("mujhe 3 din se bukhar hai"),
            AIMessage("Do you have any other symptoms?"),  # bot speaks English here
        ],
        "language": EN,
    }
    assert detect_language(state) == {"language": HINGLISH}


def test_node_short_reply_keeps_state_language():
    state = {"messages": [AIMessage("Umar kitni hai?"), HumanMessage("34")], "language": HINGLISH}
    assert detect_language(state) == {"language": HINGLISH}


def test_node_without_patient_message_changes_nothing():
    assert detect_language({"messages": [AIMessage("Namaste")]}) == {}
    assert detect_language({}) == {}
