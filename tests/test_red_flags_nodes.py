"""red_flag_check and urgent_exit. Most tests fake match_rules; one uses the real one."""

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist import nodes, rule_engine, store
from intakeassist.nodes import get_ruleset, red_flag_check, urgent_exit
from intakeassist.state import PatientHistory, RedFlagHit, Status

CONFIG = {"configurable": {"thread_id": "thread-123"}}


def _hit(rule_id="RF02_STROKE_FAST", key="emergency", partial=False):
    return RedFlagHit(
        rule_id=rule_id,
        rule_name=rule_id,
        matched_phrase="phrase",
        message_key=key,
        turn=2,
        partial=partial,
    )


@pytest.fixture
def writes(monkeypatch):
    """Record store writes instead of touching the database."""
    calls = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", a, k)))
    return calls


def _fake_rules(monkeypatch, hits):
    seen = {}

    def fake(text, history, ruleset, turn):
        seen.update(text=text, history=history, ruleset=ruleset, turn=turn)
        return hits

    monkeypatch.setattr(rule_engine, "match_rules", fake)
    return seen


STATE = {
    "messages": [
        HumanMessage("papa ka muh tedha ho gaya"),
        AIMessage("Kab se?"),
        HumanMessage("1 ghante se"),
    ],
    "patient_history": PatientHistory(age=67),
    "turn_count": 2,
    "patient_id": "SYN-004",
}


def test_matches_all_patient_text_not_bot_text(monkeypatch, writes):
    seen = _fake_rules(monkeypatch, [])
    red_flag_check(STATE, CONFIG)
    assert seen["text"] == "papa ka muh tedha ho gaya\n1 ghante se"
    assert seen["history"].age == 67
    assert seen["turn"] == 2
    assert seen["ruleset"].version == "0.5"


def test_no_hit(monkeypatch, writes):
    _fake_rules(monkeypatch, [])
    assert red_flag_check(STATE, CONFIG) == {"flags": [], "probe_repeat": None}
    assert writes == []


def test_full_hit_sets_urgent_audits_and_pins(monkeypatch, writes):
    hit = _hit()
    _fake_rules(monkeypatch, [hit])
    out = red_flag_check(STATE, CONFIG)
    assert out == {"flags": [hit], "status": Status.URGENT, "probe_repeat": None}
    assert writes[0] == ("audit", ("thread-123", [hit], "0.5"))
    assert writes[1] == ("queue", ("thread-123", "SYN-004", "urgent"), {"pinned": True})


def test_partial_hit_only_flags(monkeypatch, writes):
    hit = _hit("RF01_CARDIAC_CHEST_PAIN", partial=True)
    _fake_rules(monkeypatch, [hit])
    assert red_flag_check(STATE, CONFIG) == {"flags": [hit], "probe_repeat": None}
    assert writes == []


def test_only_full_hits_are_audited(monkeypatch, writes):
    full, partial = _hit(), _hit("RF01_CARDIAC_CHEST_PAIN", partial=True)
    _fake_rules(monkeypatch, [full, partial])
    out = red_flag_check(STATE, CONFIG)
    assert out["flags"] == [full, partial]
    assert writes[0][1][1] == [full]


def test_calls_the_real_engine_stroke_is_full_hit(writes):
    # No fake: the real match_rules on a family-reported stroke (Hinglish).
    out = red_flag_check(STATE, CONFIG)
    assert out["status"] == Status.URGENT
    (hit,) = out["flags"]
    assert hit.rule_id == "RF02_STROKE_FAST" and not hit.partial
    assert hit.message_key == "emergency" and hit.turn == 2
    assert writes[0] == ("audit", ("thread-123", [hit], "0.5"))
    assert writes[1] == ("queue", ("thread-123", "SYN-004", "urgent"), {"pinned": True})


# --- urgent_exit -----------------------------------------------------------------


@pytest.mark.parametrize("lang", ["en", "hi", "hinglish"])
def test_emergency_message_in_patient_language(lang):
    out = urgent_exit({"flags": [_hit()], "language": lang})
    expected = getattr(get_ruleset().messages["emergency"], lang).strip()
    assert out["messages"][0].content == expected
    assert "108" in expected and "112" in expected
    assert out["status"] == Status.URGENT


def test_mental_health_wins_when_it_fired():
    flags = [_hit(), _hit("RF10_SUICIDE_SELF_HARM", key="mental_health")]
    out = urgent_exit({"flags": flags, "language": "hinglish"})
    assert out["messages"][0].content == get_ruleset().messages["mental_health"].hinglish.strip()


def test_partial_mental_health_hit_does_not_choose_message():
    flags = [_hit(), _hit("RF10_SUICIDE_SELF_HARM", key="mental_health", partial=True)]
    out = urgent_exit({"flags": flags})
    assert out["messages"][0].content == get_ruleset().messages["emergency"].en.strip()


def test_language_missing_defaults_to_english():
    out = urgent_exit({"flags": [_hit()]})
    assert out["messages"][0].content == get_ruleset().messages["emergency"].en.strip()


def test_ruleset_path_resolves_from_repo_root():
    assert nodes.get_ruleset().version == "0.5"


# --- probe answers (real engine) ----------------------------------------------------

RF01 = "RF01_CARDIAC_CHEST_PAIN"


def _probe_state(reply, lang="en", index=0, ai_text=None):
    rule = next(r for r in get_ruleset().rules if r.id == RF01)
    question = getattr(rule.probe_questions, lang)[index]
    return {
        "messages": [
            HumanMessage("I have chest pain"),
            AIMessage(ai_text if ai_text is not None else question),
            HumanMessage(reply),
        ],
        "asked_probes": [f"{RF01}:{i}" for i in range(index + 1)],
        "language": lang,
        "turn_count": 2,
        "patient_id": "SYN-009",
    }


@pytest.mark.parametrize(
    ("reply", "reasked"), [("yes", []), ("pata nahi", [f"{RF01}:0"]), ("hmm", [f"{RF01}:0"])]
)
def test_probe_yes_or_second_unclear_is_a_full_hit(writes, reply, reasked):
    out = red_flag_check({**_probe_state(reply), "reasked_probes": reasked}, CONFIG)
    assert out["status"] == Status.URGENT
    (hit,) = out["flags"]
    assert (hit.rule_id, hit.partial, hit.message_key) == (RF01, False, "emergency")
    assert hit.matched_phrase == f"probe answer: {reply}" and hit.turn == 2
    assert writes[0] == ("audit", ("thread-123", [hit], "0.5"))
    assert writes[1] == ("queue", ("thread-123", "SYN-009", "urgent"), {"pinned": True})


def test_probe_no_keeps_the_partial_hit(writes):
    out = red_flag_check(_probe_state("No"), CONFIG)
    assert [(h.rule_id, h.partial) for h in out["flags"]] == [(RF01, True)]
    assert "status" not in out and writes == []


def test_second_probe_and_other_language_question_are_recognised(writes):
    # asked in Hindi, the language now detected as hinglish: still that probe
    state = _probe_state("haan", lang="hi", index=1)
    state["language"] = "hinglish"
    assert red_flag_check(state, CONFIG)["status"] == Status.URGENT


def test_reply_to_a_non_probe_message_is_not_a_probe_answer(writes):
    # e.g. the probe was asked earlier, but the last bot message is an LLM question
    out = red_flag_check(_probe_state("yes", ai_text="How old are you?"), CONFIG)
    assert all(h.partial for h in out["flags"]) and writes == []


def test_long_reply_is_truncated_in_matched_phrase(writes):
    reply = "haan " + "x" * 200
    (hit,) = red_flag_check(_probe_state(reply), CONFIG)["flags"]
    assert hit.matched_phrase == f"probe answer: {reply[:80]}"


def test_full_hit_from_rules_is_kept_over_probe_hit(writes):
    # "yes, and I am sweating" completes the RF01 combo itself: one RF01 hit only
    out = red_flag_check(_probe_state("yes, and I am sweating"), CONFIG)
    (hit,) = out["flags"]
    assert hit.rule_id == RF01 and not hit.matched_phrase.startswith("probe answer")


# --- turn of first firing ------------------------------------------------------------


def _at_turn(hit, turn):
    return hit.model_copy(update={"turn": turn})


def test_flag_keeps_the_turn_it_first_fired(monkeypatch, writes):
    partial = _hit("RF01_CARDIAC_CHEST_PAIN", partial=True)  # engine says turn 2 (now)
    _fake_rules(monkeypatch, [partial])
    state = {**STATE, "flags": [_at_turn(partial, 1)]}
    (hit,) = red_flag_check(state, CONFIG)["flags"]
    assert hit.turn == 1


def test_partial_becoming_full_gets_the_turn_it_became_full(monkeypatch, writes):
    full = _hit("RF01_CARDIAC_CHEST_PAIN")  # turn 2
    _fake_rules(monkeypatch, [full])
    state = {**STATE, "flags": [_at_turn(_hit("RF01_CARDIAC_CHEST_PAIN", partial=True), 1)]}
    out = red_flag_check(state, CONFIG)
    assert out["flags"][0].turn == 2
    assert writes[0][1][1][0].turn == 2  # the audit row has that turn too


def test_new_rule_gets_the_current_turn(monkeypatch, writes):
    _fake_rules(monkeypatch, [_hit("RF01_CARDIAC_CHEST_PAIN", partial=True)])
    (hit,) = red_flag_check({**STATE, "flags": []}, CONFIG)["flags"]
    assert hit.turn == 2


# --- a "no" probe reply is left out for the probed rule only ------------------------


def test_no_reply_mentioning_arm_does_not_complete_chest_pain(writes):
    out = red_flag_check(_probe_state("No, it is not going to my arm"), CONFIG)
    assert [(h.rule_id, h.partial) for h in out["flags"]] == [(RF01, True)]
    assert "status" not in out and writes == []


def test_no_reply_still_counts_for_other_rules(writes):
    out = red_flag_check(_probe_state("nahi par saans nahi aa rahi", lang="hinglish"), CONFIG)
    assert out["status"] == Status.URGENT
    full = {h.rule_id for h in out["flags"] if not h.partial}
    assert "RF03_SEVERE_BREATHLESSNESS" in full
    assert RF01 not in full


def test_no_reply_stays_excluded_on_later_turns(writes):
    state = _probe_state("No, it is not going to my arm")
    rule = next(r for r in get_ruleset().rules if r.id == RF01)
    state["messages"] += [AIMessage(rule.probe_questions.en[1]), HumanMessage("no")]
    state["asked_probes"] = [f"{RF01}:0", f"{RF01}:1"]
    out = red_flag_check(state, CONFIG)
    assert [(h.rule_id, h.partial) for h in out["flags"]] == [(RF01, True)]


def test_later_symptom_outside_the_no_reply_still_completes_the_combo(writes):
    state = _probe_state("No")
    state["messages"] += [
        AIMessage("How old are you?"),
        HumanMessage("45, and now pain in my left arm"),
    ]
    out = red_flag_check(state, CONFIG)
    assert out["status"] == Status.URGENT
    assert any(h.rule_id == RF01 and not h.partial for h in out["flags"])


def test_probe_no_replies_maps_reply_positions_to_the_probed_rule():
    state = _probe_state("No, it is not going to my arm")
    assert nodes.probe_no_replies(state) == {RF01: {1}}
    assert nodes.probe_no_replies(_probe_state("yes")) == {}


# --- RF04 v0.3.1 phrasings (real engine) -----------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "I started a new antibiotic and now my lips are swelling",
        "my throat feels tight",
        "hont sooj rahe hain",
        "gala tight ho raha hai",
        "मेरे होंठ फूल रहे हैं",
        "new antibiotic ke baad saans lene mein dikkat ho rahi",
        "I took a new antibiotic and it is harder to breathe",
    ],
)
def test_rf04_patient_phrasings_fire(text, writes):
    state = {"messages": [HumanMessage(text)], "turn_count": 1, "patient_id": "SYN-001"}
    out = red_flag_check(state, CONFIG)
    assert any(h.rule_id == "RF04_ANAPHYLAXIS" and not h.partial for h in out["flags"])


def test_harder_to_breathe_without_a_trigger_is_not_rf04(writes):
    state = {"messages": [HumanMessage("it is harder to breathe")], "turn_count": 1}
    out = red_flag_check(state, CONFIG)
    assert not any(h.rule_id == "RF04_ANAPHYLAXIS" for h in out["flags"])


# --- Task 15 (physician, answer b): an unclear answer is asked once more ---------------


@pytest.mark.parametrize("reply", ["pata nahi", "hmm", "not sure"])
def test_first_unclear_answer_repeats_the_same_probe(writes, reply):
    out = red_flag_check(_probe_state(reply), CONFIG)
    assert "status" not in out and writes == []
    assert out["probe_repeat"] == f"{RF01}:0"
    assert [(h.rule_id, h.partial) for h in out["flags"]] == [(RF01, True)]


def test_unclear_after_the_repeat_is_a_full_hit_never_a_loop(writes):
    state = {**_probe_state("pata nahi"), "reasked_probes": [f"{RF01}:0"]}
    out = red_flag_check(state, CONFIG)
    assert out["status"] == Status.URGENT and out["probe_repeat"] is None
    assert out["flags"][0].matched_phrase == "probe answer: pata nahi"


def test_yes_and_no_are_never_repeated(writes):
    assert red_flag_check(_probe_state("yes"), CONFIG)["probe_repeat"] is None
    assert red_flag_check(_probe_state("No"), CONFIG)["probe_repeat"] is None


# --- Task 15: rules v0.4 (physician answers c, d, e), real engine ----------------------


def _rules_hit(text, age=None):
    state = {"messages": [HumanMessage(text)], "turn_count": 1, "patient_id": "SYN-001",
             "patient_history": PatientHistory(age=age)}  # fmt: skip
    return {h.rule_id: h for h in red_flag_check(state, CONFIG)["flags"]}


@pytest.mark.parametrize(
    "text",
    [
        # Shubh's first v4 slot-4 chat, the physician's answer (e)
        "mujhe saans lene mein takleef ho rahi hai\n"
        "sab kuch dhundhla sa lag raha hai mujhe lag raha hai mujhe kuch ho jayega",
        "It's hard to breathe, my vision is blurry and I feel something bad will happen",
        "सांस लेने में तकलीफ़ है, सब धुंधला दिख रहा है, लग रहा है कुछ हो जाएगा",
    ],
)
def test_rf03_breathless_blurred_doom_is_an_emergency(text, writes):
    hit = _rules_hit(text).get("RF03_SEVERE_BREATHLESSNESS")
    assert hit is not None and not hit.partial


@pytest.mark.parametrize(
    "text",
    [
        "mujhe saans lene mein takleef ho rahi hai",  # 1 of 3
        "saans phool rahi hai aur sab dhundhla hai",  # 2 of 3
        "sab dhundhla hai, lagta hai kuch ho jayega",  # 2 of 3
        "seedhiyan chadhne pe saans boht jaldi phool jaati hai",  # v4_17 trap
    ],
)
def test_rf03_combo_needs_all_three(text, writes):
    assert "RF03_SEVERE_BREATHLESSNESS" not in _rules_hit(text)


@pytest.mark.parametrize(
    "text",
    [
        "Allergy ka koi pata nahi, bachche ko saans lene me dikkat hai",  # v2 hg_child_cold
        "koi allergy nahi hai, difficulty breathing since morning",
        "मुझे कोई एलर्जी नहीं है, सांस लेने में दिक्कत है",
        "I have a dust allergy and it is hard to breathe",
        # v0.5 fix: "allergy hui" with the one-extra-word gap matched "allergy nahi hui"
        "kabhi koi allergy nahi hui, par saans lene me dikkat hai",
        "मुझे कभी एलर्जी नहीं हुई, सांस लेने में दिक्कत है",
    ],
)
def test_rf04_bare_allergy_is_no_longer_a_trigger(text, writes):
    assert "RF04_ANAPHYLAXIS" not in _rules_hit(text)


@pytest.mark.parametrize(
    "text",
    [
        "dawai ke baad allergy ho gayi aur saans lene me dikkat hai",
        "allergy ho gai hai, gale me khujli ho rahi hai",
        "मुझे एलर्जी हो गई है और सांस लेने में दिक्कत है",
        "I had an allergic reaction and it's hard to breathe",
    ],
)
def test_rf04_allergic_reaction_still_counts(text, writes):
    hit = _rules_hit(text).get("RF04_ANAPHYLAXIS")
    assert hit is not None and not hit.partial


def test_rules_v05_review_notes():
    rules = {r.id: r for r in get_ruleset().rules}
    assert get_ruleset().version == "0.5"
    rf04 = rules["RF04_ANAPHYLAXIS"].review
    assert "v0.3.1 patient wordings are confirmed" in rf04.reviewer_notes
    assert "pending" not in rf04.applied
    assert "allergy" not in rules["RF04_ANAPHYLAXIS"].match.combos[0][0].en
    assert (
        "breathlessness with blurred vision"
        in rules["RF03_SEVERE_BREATHLESSNESS"].review.reviewer_notes
    )


def test_classifier_descriptions_match_rules_v04():
    from intakeassist.prompts import RULE_DESCRIPTIONS as d

    assert ("difficulty breathing together with blurred vision and a feeling that something "
            "bad is about to happen (all three)") in d["RF03_SEVERE_BREATHLESSNESS"]  # fmt: skip
    assert (
        'The word "allergy" alone (for example "no known allergies") does not count.'
        in (d["RF04_ANAPHYLAXIS"])
    )
