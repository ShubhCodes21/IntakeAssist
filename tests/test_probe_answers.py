"""probe_answers.classify_reply: yes / no / unclear, no LLM."""

import pytest

from intakeassist.probe_answers import classify_reply


@pytest.mark.parametrize(
    "text",
    ["yes", "Yes.", "yeah", "haan", "ha", "haa", "han", "ji", "ji haan", "haan ji", "hanji",
     "haan thoda ho raha hai", "dard haath tak ja raha hai", "paseena aa raha hai",
     "हाँ", "हां", "जी", "जी हाँ", "हाँ, पसीना आ रहा है।"],
)  # fmt: skip
def test_yes(text):
    assert classify_reply(text) == "yes"


@pytest.mark.parametrize(
    "text",
    ["no", "No.", "nope", "No, nothing like that", "not really", "nahi", "nahin", "nhi",
     "na", "nahi ji", "ji nahi", "dard nahi ho raha", "paseena nahi aa raha",
     "nahi par saans nahi aa rahi", "नहीं", "ना", "जी नहीं", "नहीं, पसीना नहीं आ रहा।"],
)  # fmt: skip
def test_no(text):
    assert classify_reply(text) == "no"


@pytest.mark.parametrize(
    "text",
    ["pata nahi", "I don't know", "I don’t know", "not sure", "maybe", "shayad",
     "पता नहीं", "मालूम नहीं",
     "haan nahi", "yes and no", "हाँ नहीं",  # both
     "the pain is on the left side", "", "   ", "hmm"],  # neither
)  # fmt: skip
def test_unclear(text):
    assert classify_reply(text) == "unclear"


@pytest.mark.parametrize(
    "text", ["I haven't seen a doctor", "No one has examined me", "it doesn't", "I don’t have that"]
)
def test_english_negative_contractions_are_no(text):
    assert classify_reply(text) == "no"


def test_words_match_whole_not_inside_other_words():
    assert classify_reply("nothing") == "no"
    assert classify_reply("hanuman") == "unclear"  # not "han"
    assert classify_reply("know") == "unclear"  # not "no"
    assert classify_reply("nai") == "no"


@pytest.mark.parametrize("language", [None, "en", "hi", "hinglish"])
def test_all_word_lists_used_whatever_the_language(language):
    assert classify_reply("haan, sweating ho raha hai", language) == "yes"
    assert classify_reply("no", language) == "no"
