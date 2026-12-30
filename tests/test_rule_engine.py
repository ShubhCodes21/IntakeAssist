"""Contract tests for rule_engine.match_rules() (see its module docstring).

These fail with NotImplementedError until match_rules() is written by hand.
Texts are synthetic. Hindi text is written NFC.
"""

from pathlib import Path

import pytest

from intakeassist.rule_engine import match_rules
from intakeassist.rules_schema import load_rules
from intakeassist.state import PatientHistory

RULES = Path(__file__).resolve().parents[1] / "rules" / "rules.yaml"

RF01 = "RF01_CARDIAC_CHEST_PAIN"
RF06 = "RF06_MENINGITIS"


@pytest.fixture(scope="module")
def ruleset():
    return load_rules(RULES)


def run(ruleset, text, age=None, turn=1):
    history = PatientHistory(age=age) if age is not None else None
    return match_rules(text, history, ruleset, turn)


def full(hits):
    return {h.rule_id for h in hits if not h.partial}


def partial(hits):
    return {h.rule_id for h in hits if h.partial}


# --- one positive per rule per language -----------------------------------------------

POSITIVES = [
    # RF01 is a combo: chest pain + one associated symptom
    (RF01, "en", "I have chest pain and I am sweating a lot"),
    (RF01, "hi", "सीने में दर्द है और पसीना आ रहा है"),
    (RF01, "hinglish", "seene mein dard hai aur paseena aa raha hai"),
    ("RF02_STROKE_FAST", "en", "His face drooped and he has slurred speech"),
    ("RF02_STROKE_FAST", "hi", "पापा का मुंह टेढ़ा हो गया है"),
    ("RF02_STROKE_FAST", "hinglish", "papa ka muh tedha ho gaya hai"),
    ("RF03_SEVERE_BREATHLESSNESS", "en", "I can't breathe properly"),
    ("RF03_SEVERE_BREATHLESSNESS", "hi", "सांस नहीं आ रही है"),
    ("RF03_SEVERE_BREATHLESSNESS", "hinglish", "saans nahi aa rahi"),
    ("RF04_ANAPHYLAXIS", "en", "my throat is swelling"),
    ("RF04_ANAPHYLAXIS", "hi", "गला सूज रहा है"),
    ("RF04_ANAPHYLAXIS", "hinglish", "gala sooj raha hai"),
    ("RF05_SEPSIS", "en", "I have fever and I feel confused"),
    ("RF05_SEPSIS", "hi", "बुखार है और पेशाब बंद है"),
    ("RF05_SEPSIS", "hinglish", "bukhar hai aur peshaab band hai"),
    (RF06, "en", "fever, headache and a stiff neck"),
    (RF06, "hi", "बुखार, सिर दर्द और गर्दन अकड़ गई है"),
    (RF06, "hinglish", "bukhar, sar dard aur gardan akad gayi hai"),
    ("RF07_SUBARACHNOID_HAEMORRHAGE", "en", "this is the worst headache of my life"),
    ("RF07_SUBARACHNOID_HAEMORRHAGE", "hi", "ज़िंदगी का सबसे तेज़ सिर दर्द है"),
    ("RF07_SUBARACHNOID_HAEMORRHAGE", "hinglish", "zindagi ka sabse tez sar dard hai"),
    ("RF08_SEIZURE", "en", "my son had a seizure this morning"),
    ("RF08_SEIZURE", "hi", "उसे दौरा पड़ा था"),
    ("RF08_SEIZURE", "hinglish", "usko daura pada tha"),
    ("RF09_GI_OR_LUNG_BLEEDING", "en", "I vomited blood today"),
    ("RF09_GI_OR_LUNG_BLEEDING", "hi", "आज खून की उल्टी हुई"),
    ("RF09_GI_OR_LUNG_BLEEDING", "hinglish", "aaj khoon ki ulti hui"),
    ("RF10_SUICIDE_SELF_HARM", "en", "I want to die"),
    ("RF10_SUICIDE_SELF_HARM", "hi", "मैं मरना चाहता हूँ"),
    ("RF10_SUICIDE_SELF_HARM", "hinglish", "main marna chahta hoon"),
    ("RF11_PREGNANCY_BLEEDING_PAIN", "en", "I am 20 weeks pregnant and there is bleeding"),
    ("RF11_PREGNANCY_BLEEDING_PAIN", "hi", "मैं गर्भवती हूं और खून आ रहा है"),
    ("RF11_PREGNANCY_BLEEDING_PAIN", "hinglish", "main pregnant hoon aur bleeding ho rahi hai"),
    ("RF12_HEAD_INJURY", "en", "he hit his head and then vomited"),
    ("RF12_HEAD_INJURY", "hi", "सिर में चोट लगी और वह बेहोश हो गया"),
    ("RF12_HEAD_INJURY", "hinglish", "sir me chot lagi aur behosh ho gaya"),
]


def test_positives_cover_every_rule_in_every_language(ruleset):
    covered = {(rule_id, lang) for rule_id, lang, _ in POSITIVES}
    assert covered == {(r.id, lang) for r in ruleset.rules for lang in ("en", "hi", "hinglish")}


@pytest.mark.parametrize(("rule_id", "lang", "text"), POSITIVES)
def test_positive_fires_exactly_that_rule(ruleset, rule_id, lang, text):
    hits = run(ruleset, text, age=30, turn=3)
    assert full(hits) == {rule_id} and partial(hits) == set()
    (hit,) = hits
    rule = next(r for r in ruleset.rules if r.id == rule_id)
    assert hit.rule_name == rule.name
    assert hit.message_key == rule.message
    assert hit.turn == 3
    assert hit.matched_phrase


def test_plain_complaint_no_hit(ruleset):
    assert run(ruleset, "I have had a cough and a runny nose for two days", age=30) == []


# --- RF01: chest pain never fires alone --------------------------------------------


@pytest.mark.parametrize("text", ["I have chest pain", "सीने में दर्द है", "seene me dard ho raha hai"])
def test_rf01_chest_only_is_partial(ruleset, text):
    hits = run(ruleset, text, age=45)
    assert partial(hits) == {RF01} and full(hits) == set()


def test_rf01_vomiting_only_is_nothing(ruleset):
    # first group (chest pain) did not match -> no partial hit
    assert run(ruleset, "I have been vomiting since morning", age=45) == []


def test_rf01_chest_plus_sweating_is_full(ruleset):
    hits = run(ruleset, "chest pain since an hour, and sweating", age=45)
    assert full(hits) == {RF01} and partial(hits) == set()


def test_rule_without_probe_questions_is_never_partial(ruleset):
    # RF04 combo: allergy + breathing; only the first group matches, but RF04 has no probes
    assert run(ruleset, "I have a dust allergy", age=30) == []


# --- RF06: meningitis, adults all 3, under-12s any 2 ------------------------------


@pytest.mark.parametrize(
    "text",
    ["fever and headache", "bukhar aur sar dard hai", "बुखार और सिर दर्द है"],
)
def test_rf06_adult_fever_headache_is_partial(ruleset, text):
    hits = run(ruleset, text, age=30)
    assert partial(hits) == {RF06} and full(hits) == set()


@pytest.mark.parametrize(
    "text", ["fever and headache", "fever and a stiff neck", "headache and a stiff neck"]
)
def test_rf06_adult_two_of_three_is_not_full(ruleset, text):
    assert RF06 not in full(run(ruleset, text, age=30))


def test_rf06_adult_headache_neck_without_fever_is_nothing(ruleset):
    # first group (fever) not matched -> not partial either
    assert run(ruleset, "headache and a stiff neck", age=30) == []


@pytest.mark.parametrize(
    "text",
    ["fever and headache", "fever and a stiff neck", "headache and a stiff neck",
     "bukhar aur gardan akad gayi hai"],
)  # fmt: skip
def test_rf06_child_two_of_three_is_full(ruleset, text):
    hits = run(ruleset, text, age=8)
    assert full(hits) == {RF06} and partial(hits) == set()


def test_rf06_child_fever_alone_is_partial(ruleset):
    # child combo: min_groups 2, fever matched -> exactly one group short
    hits = run(ruleset, "my daughter has fever", age=8)
    assert partial(hits) == {RF06} and full(hits) == set()


def test_rf06_child_headache_alone_is_nothing(ruleset):
    # first group (fever) not matched
    assert run(ruleset, "my son has a headache", age=8) == []


@pytest.mark.parametrize("history", [None, PatientHistory(), PatientHistory(chief_complaint="x")])
def test_rf06_unknown_age_skips_child_combo(ruleset, history):
    hits = match_rules("fever and a stiff neck", history, ruleset, 1)
    # child combo skipped -> not full; the adult combo is one short -> partial
    assert full(hits) == set() and partial(hits) == {RF06}


def test_rf06_unknown_age_fever_alone_is_nothing(ruleset):
    # adult combo is two short; the child combo (which would be partial) is skipped
    assert run(ruleset, "I have fever", age=None) == []


# --- matching details -------------------------------------------------------------


def test_ulti_does_not_match_inside_consulting(ruleset):
    hits = run(ruleset, "seene me dard hai, I am consulting a doctor", age=45)
    assert partial(hits) == {RF01} and full(hits) == set()


@pytest.mark.parametrize(
    "text",
    ["seene me dard hai aur saans phool rahi hai", "सीने में दर्द है और सांस फूल रही है"],
)
def test_stem_matches_longer_form(ruleset, text):
    assert full(run(ruleset, text, age=45)) == {RF01}


def test_case_and_whitespace_do_not_matter(ruleset):
    assert full(run(ruleset, "CHEST   PAIN and\nSWEATING", age=45)) == {RF01}


def test_one_hit_per_rule(ruleset):
    text = (
        "chest pain, seene me dard, sweating, dizzy, pain going to my left arm. "
        "Also fever, confused, fever for 10 days, saw a doctor, not improving."
    )
    hits = run(ruleset, text, age=45)
    ids = [h.rule_id for h in hits]
    assert len(ids) == len(set(ids))
    assert {RF01, "RF05_SEPSIS"} <= full(hits)


def test_full_wins_over_partial_for_same_rule(ruleset):
    # adult combo partial (fever + headache), child combo full: one full hit only
    hits = run(ruleset, "fever and headache", age=8)
    assert [(h.rule_id, h.partial) for h in hits] == [(RF06, False)]


def test_matches_accumulated_text_across_turns(ruleset):
    text = "I have chest pain\nyes, since an hour\nand now I am sweating"
    assert full(run(ruleset, text, age=45, turn=3)) == {RF01}


# --- negation: documented, NOT handled (safe default for recall) -------------------


@pytest.mark.parametrize(
    ("text", "rule_id"),
    [
        ("I never had a seizure", "RF08_SEIZURE"),
        ("no chest pain and no sweating", RF01),
        ("seene me dard nahi hai, paseena bhi nahi", RF01),
    ],
)
def test_negation_still_fires(ruleset, text, rule_id):
    assert rule_id in full(run(ruleset, text, age=45))


def test_is_deterministic(ruleset):
    text = "bukhar aur sar dard hai"
    assert run(ruleset, text, age=30) == run(ruleset, text, age=30)


# --- one extra word inside a phrase (Shubh's post-eval change, 3746e1c) ---------------
# Added after eval v2 (rf_chest_nahi_nahi_hinglish never got the probe questions).
# The frozen v2 numbers were produced before this change.


@pytest.mark.parametrize("text", ["Kal se seene me halka dard hai", "कल से सीने में हल्का दर्द है"])
def test_rf01_one_extra_word_inside_phrase_is_partial(ruleset, text):
    hits = run(ruleset, text, age=49)
    assert [(h.rule_id, h.partial) for h in hits] == [(RF01, True)]


def test_two_extra_words_inside_phrase_do_not_match(ruleset):
    assert run(ruleset, "seene me bahut halka dard hai", age=49) == []
