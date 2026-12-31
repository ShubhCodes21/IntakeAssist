"""ask_followup: probe questions (no LLM) and Haiku questions (mocked)."""

import json

import pytest
from conftest import text_response, tool_response
from langchain_core.messages import AIMessage, HumanMessage

from intakeassist import nodes
from intakeassist.nodes import ask_followup, get_ruleset, topics_to_ask
from intakeassist.prompts import FIELD_TOPICS
from intakeassist.state import PatientHistory, RedFlagHit


def _partial(rule_id):
    return RedFlagHit(
        rule_id=rule_id, rule_name=rule_id, matched_phrase="x",
        message_key="emergency", turn=1, partial=True,
    )  # fmt: skip


def _probes(rule_id, lang):
    rule = next(r for r in get_ruleset().rules if r.id == rule_id)
    return getattr(rule.probe_questions, lang)


# --- probe questions ---------------------------------------------------------------


@pytest.mark.parametrize("lang", ["en", "hi", "hinglish"])
def test_chest_pain_probes_sent_verbatim_one_at_a_time(lang, fake_llm):
    rule = "RF01_CARDIAC_CHEST_PAIN"
    state = {"flags": [_partial(rule)], "language": lang, "messages": []}
    first = ask_followup(state)
    assert first["messages"][0].content == _probes(rule, lang)[0]
    assert first["asked_probes"] == [f"{rule}:0"]

    state["asked_probes"] = first["asked_probes"]
    second = ask_followup(state)
    assert second["messages"][0].content == _probes(rule, lang)[1]
    assert second["asked_probes"] == [f"{rule}:0", f"{rule}:1"]
    assert fake_llm.calls == []  # no LLM for fixed probe text


def test_meningitis_first_probe_is_the_doctor_exam_question(fake_llm):
    out = ask_followup({"flags": [_partial("RF06_MENINGITIS")], "language": "en"})
    assert "doctor" in out["messages"][0].content.lower()


def test_after_all_probes_falls_back_to_llm(fake_llm):
    rule = "RF01_CARDIAC_CHEST_PAIN"
    fake_llm.queue(text_response("Since when do you have this pain?"))
    state = {
        "flags": [_partial(rule)],
        "asked_probes": [f"{rule}:0", f"{rule}:1"],
        "messages": [HumanMessage("chest pain")],
        "patient_history": PatientHistory(chief_complaint="chest pain"),
    }
    out = ask_followup(state)
    assert out["messages"][0].content == "Since when do you have this pain?"
    assert "asked_probes" not in out


def test_full_hit_or_rule_without_probes_is_ignored(fake_llm):
    fake_llm.queue(text_response("q"))
    hit = _partial("RF02_STROKE_FAST")  # RF02 has no probe questions
    ask_followup({"flags": [hit], "messages": [HumanMessage("hi")]})
    assert len(fake_llm.calls) == 1


# --- what to ask -----------------------------------------------------------------


def test_topic_order_and_grouping():
    h = PatientHistory()
    assert topics_to_ask({"patient_history": h}) == ["chief_complaint"]
    h = PatientHistory(chief_complaint="cough", onset="2 days ago")
    assert topics_to_ask({"patient_history": h}) == ["age"]
    h = PatientHistory(chief_complaint="cough", onset="2 days ago", age=30)
    assert topics_to_ask({"patient_history": h}) == ["conditions", "medications", "allergies"]
    h = PatientHistory(chief_complaint="c", onset="o", age=30, medications=[])
    assert topics_to_ask({"patient_history": h}) == ["conditions", "allergies"]


def test_vaccines_after_the_group_for_50_plus():
    h = PatientHistory(
        chief_complaint="c", onset="o", age=60, conditions=[], medications=[], allergies=[]
    )
    assert topics_to_ask({"patient_history": h}) == ["vaccinations"]


DONE = dict(chief_complaint="c", onset="o", age=30, conditions=[], medications=[], allergies=[])


def test_wrapup_topics_are_missing_optional_plus_anything_else():
    h = PatientHistory(**DONE)
    assert topics_to_ask({"patient_history": h}) == [
        "duration", "location", "associated_symptoms", "anything_else",
    ]  # fmt: skip
    h = PatientHistory(**DONE, location="head", associated_symptoms=[])
    assert topics_to_ask({"patient_history": h}) == ["duration", "anything_else"]
    h = PatientHistory(**DONE, duration="constant", location="head", associated_symptoms=[])
    assert topics_to_ask({"patient_history": h}) == ["anything_else"]


def test_wrapup_is_one_message_and_sets_flag(fake_llm):
    fake_llm.queue(text_response("Where is the pain, and is there anything else?"))
    out = ask_followup({"patient_history": PatientHistory(**DONE)})
    assert out["wrapup_asked"] is True
    assert len(out["messages"]) == 1 and len(fake_llm.calls) == 1
    user = fake_llm.calls[0]["messages"][0]["content"]
    for f in ("duration", "location", "associated_symptoms", "anything_else"):
        assert f"- {FIELD_TOPICS[f]}" in user


def test_no_wrapup_flag_while_required_missing(fake_llm):
    fake_llm.queue(text_response("When did it start?"))
    out = ask_followup({"patient_history": PatientHistory(chief_complaint="c")})
    assert "wrapup_asked" not in out


def test_probe_question_does_not_set_wrapup(fake_llm):
    out = ask_followup(
        {"patient_history": PatientHistory(**DONE), "flags": [_partial("RF01_CARDIAC_CHEST_PAIN")]}
    )
    assert "wrapup_asked" not in out and fake_llm.calls == []


# --- the LLM call ----------------------------------------------------------------


def test_llm_call_shape(fake_llm):
    fake_llm.queue(text_response("Aapko yeh pareshani kab se hai?"))
    state = {
        "messages": [HumanMessage("mujhe bukhar hai"), AIMessage("Namaste")],
        "language": "hinglish",
        "patient_history": PatientHistory(chief_complaint="bukhar"),
    }
    out = ask_followup(state)
    call = fake_llm.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert "Hinglish" in call["system"]
    user = call["messages"][0]["content"]
    assert "Patient: mujhe bukhar hai" in user
    assert f"- {FIELD_TOPICS['onset']}" in user
    assert "Patient id" not in user
    assert [t["name"] for t in call["tools"]] == ["normalize_medication"]
    msg = out["messages"][0]
    assert msg.content == "Aapko yeh pareshani kab se hai?" and msg.id


def test_tool_loop_runs_past_visits(fake_llm, monkeypatch):
    monkeypatch.setattr(
        nodes, "call_tool", lambda name, args: json.dumps({"visits": [{"x": args}]})
    )
    fake_llm.queue(
        tool_response("get_past_visits", {"patient_id": "SYN-004"}, tool_id="tu_9"),
        text_response("Is this about your sugar follow-up?"),
    )
    state = {"messages": [HumanMessage("hello")], "patient_id": "SYN-004"}
    out = ask_followup(state)
    assert out["messages"][0].content == "Is this about your sugar follow-up?"
    second = fake_llm.calls[1]
    assert [t["name"] for t in second["tools"]] == ["normalize_medication", "get_past_visits"]
    result = second["messages"][2]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "tu_9"
    assert "SYN-004" in result["content"]


def test_tool_rounds_are_capped(fake_llm):
    fake_llm.respond_with(
        lambda kw: (
            text_response("final question")
            if kw["tool_choice"] == {"type": "none"}
            else tool_response("normalize_medication", {"name": "dolo"})
        )
    )
    out = ask_followup({"messages": [HumanMessage("I take dolo")]})
    assert out["messages"][0].content == "final question"
    assert len(fake_llm.calls) == nodes.MAX_TOOL_ROUNDS + 1


def test_failing_tool_returns_error_not_crash(fake_llm, monkeypatch):
    def boom(name, args):
        raise RuntimeError("db down")

    monkeypatch.setattr(nodes, "call_tool", boom)
    fake_llm.queue(tool_response("get_past_visits", {"patient_id": "SYN-004"}), text_response("q?"))
    ask_followup({"messages": [HumanMessage("hi")], "patient_id": "SYN-004"})
    result = fake_llm.calls[1]["messages"][2]["content"][0]["content"]
    assert json.loads(result) == {"error": "RuntimeError"}


def test_empty_model_reply_raises(fake_llm):
    fake_llm.queue(text_response("   "))
    with pytest.raises(RuntimeError):
        ask_followup({"messages": [HumanMessage("hi")]})


# --- v2 prompt rules (after eval v1) ---------------------------------------------------


def test_v2_followup_prompt_rules():
    from intakeassist.prompts import ASK_FOLLOWUP_SYSTEM as p

    assert "Never suggest possible answers" in p
    for filler in ("दुरुस्त", "मिलकर अच्छा लगा", "पूरी तरह से"):
        assert filler in p
    assert "emergency number" in p and "Never tell the patient what to do" in p
    assert '"your medicine"' in p


def test_v2_extract_prompt_rules():
    from intakeassist.prompts import EXTRACT_SYSTEM as p

    assert "only medicines the patient says they take now" in p
    assert "Never take a location from the assistant's question" in p
    assert "past illness the patient says is over" in p


# --- Task 10c: never the same topics twice in a row; acknowledgement; "not known" ------

VACC_ONLY = dict(DONE, age=60)  # 50+: only vaccinations missing


def test_same_topics_are_not_asked_twice_in_a_row():
    h = PatientHistory(**VACC_ONLY)
    assert topics_to_ask({"patient_history": h}) == ["vaccinations"]
    # vaccinations were just asked and are still missing -> the wrap-up instead
    assert topics_to_ask({"patient_history": h, "last_topics": ["vaccinations"]}) == [
        "duration", "location", "associated_symptoms", "anything_else",
    ]  # fmt: skip
    # ...and after the wrap-up, vaccinations may come up again
    wrap = ["duration", "location", "associated_symptoms", "anything_else"]
    assert topics_to_ask({"patient_history": h, "last_topics": wrap}) == ["vaccinations"]


def test_repeated_group_moves_to_the_next_missing_group():
    h = PatientHistory(chief_complaint="c", onset="o", age=60)
    group = ["conditions", "medications", "allergies"]
    assert topics_to_ask({"patient_history": h}) == group
    assert topics_to_ask({"patient_history": h, "last_topics": group}) == ["vaccinations"]
    h = PatientHistory(chief_complaint="c")
    assert topics_to_ask({"patient_history": h, "last_topics": ["onset"]}) == ["age"]


def test_ask_followup_records_last_topics_and_a_probe_clears_them(fake_llm):
    fake_llm.queue(text_response("Which vaccines have you taken as an adult?"))
    out = ask_followup({"patient_history": PatientHistory(**VACC_ONLY)})
    assert out["last_topics"] == ["vaccinations"]
    out = ask_followup(
        {"patient_history": PatientHistory(**DONE), "flags": [_partial("RF01_CARDIAC_CHEST_PAIN")],
         "last_topics": ["vaccinations"]}
    )  # fmt: skip
    assert out["last_topics"] == []


def test_10c_followup_prompt_acknowledges_distress():
    from intakeassist.prompts import ASK_FOLLOWUP_SYSTEM as p

    assert "At most a few words of thanks or acknowledgement before the" in p
    assert "describes real pain, fear or distress, begin" in p
    assert "brief acknowledgement that expresses empathy only" in p
    assert "Never reassure and never judge how serious it is" in p
    for phrase in ("don't worry", "it's nothing serious", "fikar mat kariye",
                   "chinta mat kijiye", "sab theek ho jayega", "Sun ke bura laga"):  # fmt: skip
        assert phrase in p


def test_10c_extract_prompt_records_not_known():
    from intakeassist.prompts import EXTRACT_SYSTEM as p

    assert 'record that field as a list with the single item "not known"' in p
    assert '"I don\'t know of any" means none: record an empty list.' in p
    assert "record []" not in p  # v4-regression: brackets made the model write "[]"


def test_10c_acknowledgement_once_not_for_mild_never_an_apology():
    from intakeassist.prompts import ASK_FOLLOWUP_SYSTEM as p

    assert "Only the first time the patient describes real pain, fear or distress" in p
    assert "At most once per conversation" in p
    assert "Not for mild, everyday complaints." in p
    assert 'Never apologise ("sorry for your trouble", "माफ़ी चाहते हैं").' in p


# --- Task 15: the repeated probe question ----------------------------------------------


def test_repeat_is_sent_verbatim_once_and_recorded(fake_llm):
    rf01 = "RF01_CARDIAC_CHEST_PAIN"
    state = {"patient_history": PatientHistory(**DONE), "flags": [_partial(rf01)],
             "asked_probes": [f"{rf01}:0", f"{rf01}:1"], "probe_repeat": f"{rf01}:1",
             "language": "hinglish"}  # fmt: skip
    assert nodes.next_probe(state) == (f"{rf01}:1", _probes(rf01, "hinglish")[1])
    out = ask_followup(state)
    assert out["messages"][0].content == _probes(rf01, "hinglish")[1]
    assert out["reasked_probes"] == [f"{rf01}:1"] and out["probe_repeat"] is None
    assert "asked_probes" not in out and fake_llm.calls == []
    # once repeated, never again
    done = {**state, "reasked_probes": [f"{rf01}:1"]}
    assert nodes.next_probe(done) is None


def test_route_sends_a_repeat_to_ask_followup_without_graph_changes():
    from intakeassist.graph import route_after_red_flags

    rf01 = "RF01_CARDIAC_CHEST_PAIN"
    state = {"patient_history": PatientHistory(**DONE), "flags": [_partial(rf01)],
             "asked_probes": [f"{rf01}:0", f"{rf01}:1"], "probe_repeat": f"{rf01}:0",
             "wrapup_asked": True, "turn_count": 8}  # fmt: skip
    assert route_after_red_flags(state) == "ask_followup"
    assert route_after_red_flags({**state, "probe_repeat": None}) == "summarize"
