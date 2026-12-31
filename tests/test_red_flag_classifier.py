"""Task 10c: the second-layer red-flag classifier inside red_flag_check (LLM mocked).

The classifier can only ADD hits: a suspected rule with probe questions -> partial hit
(probes are asked); without probe questions -> full hit; RF10 -> the mental-health
message. It never removes a rule hit, and a failed call keeps the rule result.
"""

from __future__ import annotations

import logging

import pytest
from langchain_core.messages import AIMessage, HumanMessage
from test_e2e import ScriptedLLM, cfg, last_ai, say, use

from intakeassist import nodes, prompts
from intakeassist.llm import CacheMiss
from intakeassist.nodes import classifier_window, get_ruleset
from intakeassist.state import PatientHistory, Status

RF01 = "RF01_CARDIAC_CHEST_PAIN"
ASK = "How old are you, and do you have any illnesses, medicines or allergies?"


@pytest.fixture
def app():
    from langgraph.checkpoint.memory import InMemorySaver

    from intakeassist.db import make_serializer
    from intakeassist.graph import build_graph

    return build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))


@pytest.fixture
def writes(monkeypatch):
    from intakeassist import store

    calls: list[tuple] = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", *a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", *a)))
    return calls


def probes(lang="en"):
    rule = next(r for r in get_ruleset().rules if r.id == RF01)
    return getattr(rule.probe_questions, lang)


# --- the prompt and the rule descriptions ----------------------------------------------


def test_rule_descriptions_cover_every_rule_and_reach_the_prompt(app, writes):
    assert set(prompts.RULE_DESCRIPTIONS) == {r.id for r in get_ruleset().rules}
    fake = use(ScriptedLLM([{"chief_complaint": "cough"}], [ASK]))
    say(app, cfg(), "I have a cough")
    (call,) = fake.classifier_calls
    for rule_id, text in prompts.RULE_DESCRIPTIONS.items():
        assert f"- {rule_id}: {text}" in call["system"]
    assert call["model"] == "claude-haiku-5-5" and call["thinking"] == {"type": "disabled"}
    assert call["tool_choice"] == {"type": "tool", "name": "report_red_flags"}
    assert "dard se mar gaya" in call["system"]
    assert "Patient: I have a cough" in call["messages"][0]["content"]
    assert "Patient's age: not known" in call["messages"][0]["content"]


def test_window_is_the_last_three_patient_messages_and_the_question_before():
    msgs = [
        HumanMessage("p1"), AIMessage("a1"), HumanMessage("p2"), AIMessage("a2"),
        HumanMessage("p3"), AIMessage("a3"), HumanMessage("p4"),
    ]  # fmt: skip
    transcript, patient = classifier_window(msgs)
    assert patient == ["p2", "p3", "p4"]
    assert transcript.splitlines() == [
        "Assistant: a1", "Patient: p2", "Assistant: a2", "Patient: p3",
        "Assistant: a3", "Patient: p4",
    ]  # fmt: skip
    assert classifier_window([]) == ("", [])


# --- it adds hits ---------------------------------------------------------------------


def test_suspected_rule_with_probes_is_a_partial_hit_and_probes_are_asked(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "seena dard"}, {}, {}], [ASK]))
    fake.suspect([(RF01, "inka seena boht dard kar raha hai")])
    config = cfg()
    r1 = say(app, config, "inka seena boht dard kar raha hai")
    assert [(h.rule_id, h.partial, h.source) for h in r1["flags"]] == [(RF01, True, "classifier")]
    assert r1["flags"][0].matched_phrase == "classifier: inka seena boht dard kar raha hai"
    assert last_ai(r1) == probes("hinglish")[0]
    # turn 2: the classifier suspects nothing now; its partial hit is carried over
    r2 = say(app, config, "nahi")
    assert last_ai(r2) == probes("hinglish")[1]
    r3 = say(app, config, "nahi")
    assert r3.get("status") != Status.URGENT and last_ai(r3) == ASK
    assert writes == []


def test_yes_to_a_classifier_probe_exits(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "seena dard"}, {}], []))
    fake.suspect([(RF01, "seena boht dard")])
    config = cfg()
    say(app, config, "inka seena boht dard kar raha hai")
    r = say(app, config, "haan, gale tak ja raha hai")
    assert r["status"] == Status.URGENT
    full = [h for h in r["flags"] if not h.partial]
    assert [(h.rule_id, h.matched_phrase) for h in full] == [
        (RF01, "probe answer: haan, gale tak ja raha hai")
    ]


def test_suspected_rule_without_probes_is_a_full_hit_and_audited(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "collapsed"}], []))
    fake.suspect([("RF08_SEIZURE", "his whole body was jerking")])
    r = say(app, cfg(), "My brother collapsed and his whole body was jerking, now drowsy.")
    assert r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["emergency"].en.strip()
    (audit, queue) = writes
    (hit,) = audit[2]
    assert (hit.rule_id, hit.source, hit.partial) == ("RF08_SEIZURE", "classifier", False)
    assert hit.matched_phrase == "classifier: his whole body was jerking"


def test_self_harm_gets_the_mental_health_message(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "low mood"}], []))
    fake.suspect([("RF10_SUICIDE_SELF_HARM", "everyone would be better off without me")])
    r = say(app, cfg(), "Honestly, everyone would be better off without me.")
    assert r["status"] == Status.URGENT
    assert last_ai(r) == get_ruleset().messages["mental_health"].en.strip()


# --- what it must not do -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("rule_id", "quote"),
    [
        ("RF08_SEIZURE", "body was jerking"),  # not in the patient's words
        ("RF08_SEIZURE", "How old are you"),  # the assistant's words, not the patient's
        ("RF99_MADE_UP", "I have a cough"),  # not a rule
        ("RF08_SEIZURE", ""),  # empty quote
    ],
)
def test_unsupported_suggestions_are_dropped(app, writes, rule_id, quote):
    fake = use(ScriptedLLM([{"chief_complaint": "cough"}, {}], [ASK, ASK]))
    config = cfg()
    say(app, config, "I have a cough")
    fake.suspect([(rule_id, quote)])
    r = say(app, config, "Since Monday")
    assert r.get("status") != Status.URGENT and r["flags"] == [] and writes == []


@pytest.mark.parametrize(
    ("said", "quote"),
    [
        ("I can’t stop shaking and I fell", "I can't stop shaking"),  # curly apostrophe
        ("मेरी साँस नहीं आ रही", "सांस नहीं आ रही"),  # chandrabindu vs anusvara
        ("Mujhe   jhatke aaye   the", "mujhe jhatke aaye"),  # case and spaces
    ],
)
def test_quotes_are_compared_with_rule_engine_normalize(app, writes, said, quote):
    fake = use(ScriptedLLM([{"chief_complaint": "x"}], []))
    fake.suspect([("RF08_SEIZURE", quote)])
    r = say(app, cfg(), said)
    assert r["status"] == Status.URGENT


def test_it_never_removes_or_replaces_a_rule_hit(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "chest pain"}], []))
    fake.suspect([(RF01, "chest pain"), ("RF06_MENINGITIS", "fever")])
    r = say(app, cfg(), "I have chest pain and fever")
    got = {(h.rule_id, h.partial, h.source) for h in r["flags"]}
    assert got == {(RF01, True, "rules"), ("RF06_MENINGITIS", True, "classifier")}
    assert last_ai(r) == probes()[0]  # the rule's partial hit comes first


def test_skipped_when_the_rules_already_gave_a_full_hit(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "face drooping"}], []))
    r = say(app, cfg(), "papa ka muh tedha ho gaya")
    assert r["status"] == Status.URGENT and fake.classifier_calls == []


@pytest.mark.parametrize("first", ["I have chest pain", "inka seena boht dard kar raha hai"])
def test_re_suspicion_after_probes_answered_no_does_not_re_ask_or_escalate(app, writes, first):
    """Shubh's test: after all of a rule's probes were asked and answered "no", the
    classifier suspecting that rule again (from an older message still in its window)
    must not re-ask the probes or escalate."""
    fake = use(ScriptedLLM([{"chief_complaint": "chest pain"}, {}, {}, {}], [ASK, ASK]))
    config = cfg()
    fake.suspect([(RF01, first)])  # turn 1 (for the seena wording, the only source)
    say(app, config, first)
    say(app, config, "No")
    fake.suspect([(RF01, first)], [(RF01, first)])  # turns 3 and 4: re-suspected
    r3 = say(app, config, "No, nothing like that")
    assert last_ai(r3) == ASK and r3.get("status") != Status.URGENT
    r4 = say(app, config, "I am 45, no illnesses")
    assert last_ai(r4) == ASK and r4.get("status") != Status.URGENT
    assert r4["asked_probes"] == [f"{RF01}:0", f"{RF01}:1"]
    assert writes == []
    assert len(fake.classifier_calls) == 4


# --- failures -------------------------------------------------------------------------------


def test_failed_call_keeps_the_rule_result_and_is_logged(app, writes, caplog):
    fake = use(ScriptedLLM([{"chief_complaint": "chest pain"}], []))
    fake.suspect(RuntimeError("API down"))
    with caplog.at_level(logging.WARNING, logger="intakeassist.nodes"):
        r = say(app, cfg(), "I have chest pain")
    assert [(h.rule_id, h.partial) for h in r["flags"]] == [(RF01, True)]
    assert last_ai(r) == probes()[0]
    assert "red-flag classifier failed" in caplog.text


def test_a_refused_call_is_not_swallowed(app, writes):
    fake = use(ScriptedLLM([{"chief_complaint": "cough"}], []))
    fake.suspect(CacheMiss("not cached"))
    with pytest.raises(CacheMiss):
        say(app, cfg(), "I have a cough")


def test_budget_exceeded_is_a_refused_call():
    from intakeassist.eval_harness import BudgetExceeded
    from intakeassist.llm import LLMCallRefused

    assert issubclass(BudgetExceeded, LLMCallRefused)
    assert issubclass(CacheMiss, LLMCallRefused)


def test_age_from_the_history_is_passed(fake_llm):
    fake_llm.suspect([])
    state = {
        "messages": [HumanMessage("bukhar hai")],
        "patient_history": PatientHistory(age=6),
    }
    assert nodes.classify_red_flags(state, get_ruleset()) == []
    assert "Patient's age: 6" in fake_llm.classifier_calls[0]["messages"][0]["content"]


def test_10c_classifier_prompt_forbids_inferring_a_sign(app, writes):
    assert (
        "Do not infer a sign from a risk factor or another symptom; the patient must "
        "describe that sign itself." in prompts.RED_FLAG_CHECK_SYSTEM
    )
