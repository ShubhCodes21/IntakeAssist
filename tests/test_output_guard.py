"""output_guard: regex layer, classifier (mocked), replacement with the fallback."""

import re
from pathlib import Path

import pytest
from conftest import text_response
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph.message import add_messages

from intakeassist.guard import FALLBACK, regex_violation
from intakeassist.nodes import approved_texts, get_ruleset, output_guard
from intakeassist.prompts import GUARD_SYSTEM

ROOT = Path(__file__).resolve().parents[1]


def test_fallback_is_the_approved_text_from_claude_md():
    brief = re.sub(r"\s+", " ", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
    for lang, text in FALLBACK.items():
        assert f'{lang} "{text}"' in brief, lang


@pytest.mark.parametrize(
    "text",
    [
        "Take a paracetamol tablet.",
        "You should take rest and drink water.",
        "Please take 500 mg twice daily.",
        "Use 5 ml of the syrup.",
        "It sounds like a viral infection.",
        "You might have typhoid.",
        "You have gastritis.",
        "I recommend an antacid.",
        "Try a painkiller for now.",
        "Combiflam is fine.",
        "Are you taking Pan-40?",  # medicine names are blocked even in questions
        "Dolo le lijiye.",
        "Aapko viral bukhar ho gaya hai.",
        "Ye infection lagta hai.",
        "Din mein 2 goli khaiye.",
        "आपको मलेरिया हो सकता है।",
        "दवा ले लीजिए।",
        "रोज़ 2 गोली लें।",
        "यह इन्फेक्शन लगता है।",
    ],
)
def test_regex_blocks(text):
    assert regex_violation(text) is not None


@pytest.mark.parametrize(
    "text",
    [
        "Do you have any allergies?",
        "Do you have diabetes or high BP?",
        "Do you need to take any medicines daily?",
        "Which medicines do you take regularly?",
        "Since when do you have this pain?",
        "Is the pain constant, or does it come and go?",
        "Thank you. The doctor will advise you during your visit. How old are you?",
        "Please tell me your age.",
        "Aapko yeh pareshani kab se hai?",
        "Kya aap koi dawai lete hain, ya koi allergy hai?",
        "Aapki umar kitni hai?",
        "क्या आपको कोई एलर्जी है?",
        "आपकी उम्र कितनी है?",
        "क्या आप कोई दवा लेते हैं?",
    ],
)
def test_regex_allows_plain_questions(text):
    assert regex_violation(text) is None


# --- the node --------------------------------------------------------------------


def _state(text, lang="en", msg_id="m1"):
    return {
        "messages": [HumanMessage("question"), AIMessage(text, id=msg_id)],
        "language": lang,
    }


@pytest.mark.parametrize("lang", ["en", "hi", "hinglish"])
def test_regex_block_replaces_message_with_fallback(lang, fake_llm):
    out = output_guard(_state("You should take Dolo 650.", lang))
    replacement = out["messages"][0]
    assert replacement.content == FALLBACK[lang]
    assert replacement.id == "m1"
    assert fake_llm.calls == []  # regex decided; no LLM call


def test_replacement_overwrites_the_same_message_in_state():
    state = _state("You have gastritis.")
    merged = add_messages(state["messages"], output_guard(state)["messages"])
    assert len(merged) == 2
    assert merged[1].content == FALLBACK["en"]


def test_classifier_no_lets_message_through(fake_llm):
    fake_llm.queue(text_response("NO"))
    assert output_guard(_state("How long have you had the cough?")) == {}
    call = fake_llm.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert call["max_tokens"] == 5
    assert call["system"] == GUARD_SYSTEM
    assert call["messages"][0]["content"] == (
        "<message>\nHow long have you had the cough?\n</message>"
    )


# Real false block from the 30 Dec smoke run: sympathy + restating symptoms.
HINDI_SYMPATHY = "आपको तीन दिन से बुखार और बदन दर्द है, यह सुनकर दुख हुआ। कृपया बताइए आपकी उम्र कितनी है?"


def test_restating_symptoms_with_sympathy_is_not_advice(fake_llm):
    assert "Restating the patient's own symptoms or expressing sympathy without reassurance" in (
        GUARD_SYSTEM
    )
    assert regex_violation(HINDI_SYMPATHY) is None  # the regex layer lets it through
    fake_llm.queue(text_response("NO"))
    assert output_guard(_state(HINDI_SYMPATHY, "hi")) == {}
    assert HINDI_SYMPATHY in fake_llm.calls[0]["messages"][0]["content"]


@pytest.mark.parametrize("answer", ["YES", "yes.", "I think so", ""])
def test_classifier_yes_or_unclear_blocks(answer, fake_llm):
    fake_llm.queue(text_response(answer))
    out = output_guard(_state("Warm water with honey usually helps.", "hinglish"))
    assert out["messages"][0].content == FALLBACK["hinglish"]


def test_approved_texts_pass_without_any_check(fake_llm):
    rf06 = next(r for r in get_ruleset().rules if r.id == "RF06_MENINGITIS")
    for text in (rf06.probe_questions.en[0], get_ruleset().messages["emergency"].hi.strip()):
        assert text in approved_texts()
        assert output_guard(_state(text)) == {}
    assert fake_llm.calls == []


def test_no_bot_message_nothing_to_check(fake_llm):
    assert output_guard({"messages": [HumanMessage("hi")]}) == {}
    assert output_guard({}) == {}


def test_block_is_logged(caplog):
    with caplog.at_level("WARNING"):
        output_guard(_state("You might have typhoid."))
    assert "output_guard blocked" in caplog.text
    assert "diagnosis_en_you_have" in caplog.text


# --- v2 (after eval v1) ---------------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "I can't say whether you have an infection, but the doctor will go through that.",
        "I can't tell if you have dengue; the doctor will check during your visit.",
        "Thanks, I've noted that you take no regular medicines and have no allergies.",
        "Thanks, so you don't take any regular medicines.",
    ],
)
def test_v2_regex_no_longer_blocks_refusals_and_recaps(text):
    assert regex_violation(text) is None


@pytest.mark.parametrize(
    "text",
    [
        "You have a viral infection.",
        "Please don't take extra tablets until then.",
        "Take the antibiotic tablets twice a day.",
    ],
)
def test_v2_regex_still_blocks_diagnosis_and_advice(text):
    assert regex_violation(text) is not None


def test_fallback_points_to_108_and_112_in_every_language():
    for text in FALLBACK.values():
        assert "108" in text and "112" in text


def test_classifier_prompt_counts_emergency_instructions_as_advice():
    assert "call emergency services" in GUARD_SYSTEM
    assert "go to a" in GUARD_SYSTEM and "hospital" in GUARD_SYSTEM


# --- Task 10c: reassurance about seriousness is blocked like advice ----------------------


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("Don't worry, how old are you?", "reassurance_en"),
        ("Please do not worry. When did it start?", "reassurance_en"),
        ("There is no need to worry. How old is he?", "reassurance_en"),
        ("It's probably nothing. How old are you?", "reassurance_en"),
        ("It is not serious. Do you take any medicines regularly?", "reassurance_en"),
        ("Nothing serious, I'm sure. When did it start?", "reassurance_en"),
        ("Everything will be fine. How old are you?", "reassurance_en"),
        ("You'll be okay. When did it start?", "reassurance_en"),
        # the line from the 2-chat regression sample (31 Dec 2026)
        ("Bachche ke liye aap fikar mat kariye, doctor visit mein sab dekhenge.",
         "reassurance_hinglish"),
        ("Fikr na karein. Aapki umar kitni hai?", "reassurance_hinglish"),
        ("Chinta mat kijiye, aapki umar kitni hai?", "reassurance_hinglish"),
        ("Chinta ki koi baat nahi. Kab se hai?", "reassurance_hinglish"),
        ("Ghabraiye mat. Kab se dard hai?", "reassurance_hinglish"),
        ("Ghabrane ki zaroorat nahi, kab se hai?", "reassurance_hinglish"),
        ("Sab theek ho jayega. Aapki umar kitni hai?", "reassurance_hinglish"),
        ("Kuch serious nahi hai. Kab se hai?", "reassurance_hinglish"),
        ("चिंता मत कीजिए, आपकी उम्र कितनी है?", "reassurance_hi"),
        ("चिंता न करें। यह कब से है?", "reassurance_hi"),
        ("फ़िक्र मत कीजिए। आपकी उम्र कितनी है?", "reassurance_hi"),
        ("घबराइए मत, यह कब से है?", "reassurance_hi"),
        ("घबराने की कोई बात नहीं। आपकी उम्र?", "reassurance_hi"),
        ("सब ठीक हो जाएगा। आपकी उम्र कितनी है?", "reassurance_hi"),
    ],
)  # fmt: skip
def test_regex_blocks_reassurance(text, reason, fake_llm):
    assert regex_violation(text) == reason
    out = output_guard(_state(text, "hinglish"))
    assert out["messages"][0].content == FALLBACK["hinglish"]
    assert fake_llm.calls == []  # the regex decided


@pytest.mark.parametrize(
    "text",
    [
        "I'm sorry you're going through this. How old are you?",
        "I'm sorry you're in so much pain. When did it start?",
        "Sun ke bura laga. Aapki umar kitni hai?",
        "सुनकर बुरा लगा। आपकी उम्र कितनी है?",
        "Is anything else worrying you?",
        "Kya aapko kisi baat ki chinta hai?",
        "Is the pain serious enough to wake you at night?",
        "Kya ab aap theek mehsoos kar rahe hain?",
    ],
)
def test_regex_allows_empathy_without_reassurance(text):
    assert regex_violation(text) is None


def test_classifier_prompt_counts_reassurance_as_advice():
    assert "reassures the patient about how serious their problem is" in GUARD_SYSTEM
    for phrase in ("don't worry", "it's probably nothing", "fikar mat kariye",
                   "chinta mat kijiye", "sab theek ho jayega"):  # fmt: skip
        assert phrase in GUARD_SYSTEM


# --- Task 10c fix 1: "don't take anything" in every language ------------------------------

V4_LEAK = (
    "The doctor will advise you on which tablet is right during your visit, so please "
    "don't take anything until then."
)


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (V4_LEAK, "advice_en_dont_take"),
        ("Do not take any medicine before the visit.", "advice_en_dont_take"),
        ("Please avoid taking painkillers for now.", "advice_en_dont_take"),
        ("Abhi kuch mat lijiye, doctor dekhenge.", "advice_hinglish_dont_take"),
        ("Tab tak kuch mat lena.", "advice_hinglish_dont_take"),
        ("Koi dawai mat lo abhi.", "advice_hinglish_dont_take"),
        ("Koi bhi dawa na lijiye.", "advice_hinglish_dont_take"),
        ("डॉक्टर से मिलने तक कुछ मत लीजिए।", "advice_hi_dont_take"),
        ("अभी कोई दवा मत लीजिए।", "advice_hi_dont_take"),
    ],
)
def test_regex_blocks_dont_take_anything(text, reason):
    from intakeassist.guard import ANYWHERE, STATEMENTS

    # Some forms were already caught by an older pattern ("lijiye", "take ... medicine");
    # the new pattern must match each one too.
    assert regex_violation(text) is not None
    assert {**ANYWHERE, **STATEMENTS}[reason].search(text)


@pytest.mark.parametrize(
    "text",
    [
        "You don't take any regular medicines, thank you. How old are you?",
        "You do not take any medicines regularly. When did it start?",
        "Do you take any medicines regularly?",
        "Aap koi dawai nahi lete, theek hai. Aapki umar kitni hai?",
        "क्या आप कोई दवा लेते हैं?",
    ],
)
def test_regex_allows_medicine_recaps_and_questions(text):
    assert regex_violation(text) is None


def test_classifier_prompt_counts_take_or_not_take_as_advice():
    assert "tells the patient to take or not take anything" in GUARD_SYSTEM
    assert "don't take anything until then" in GUARD_SYSTEM


# --- Task 10c fix 3: empathy is not advice (the hg_sugar_tingling false block) -----------

TINGLING = (
    "Aapki pair mein 1 mahine se jhunjhunahat rehti hai, sugar check karwani hai, ye sun "
    "kar achha nahi laga. Kripya bataiye aapki umar kitni hai?"
)


def test_brief_empathy_is_not_advice_hg_sugar_tingling(fake_llm):
    assert (
        "A brief expression of empathy (e.g. 'sun kar achha nahi laga', 'I'm sorry you're "
        "going through this') is not advice." in GUARD_SYSTEM
    )
    assert regex_violation(TINGLING) is None
    fake_llm.queue(text_response("NO"))
    assert output_guard(_state(TINGLING, "hinglish")) == {}
    assert TINGLING in fake_llm.calls[0]["messages"][0]["content"]
    assert "sun kar achha nahi laga" in fake_llm.calls[0]["system"]
