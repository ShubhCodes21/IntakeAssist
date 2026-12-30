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
    assert seen["ruleset"].version == "0.3"


def test_no_hit(monkeypatch, writes):
    _fake_rules(monkeypatch, [])
    assert red_flag_check(STATE, CONFIG) == {"flags": []}
    assert writes == []


def test_full_hit_sets_urgent_audits_and_pins(monkeypatch, writes):
    hit = _hit()
    _fake_rules(monkeypatch, [hit])
    out = red_flag_check(STATE, CONFIG)
    assert out == {"flags": [hit], "status": Status.URGENT}
    assert writes[0] == ("audit", ("thread-123", [hit], "0.3"))
    assert writes[1] == ("queue", ("thread-123", "SYN-004", "urgent"), {"pinned": True})


def test_partial_hit_only_flags(monkeypatch, writes):
    hit = _hit("RF01_CARDIAC_CHEST_PAIN", partial=True)
    _fake_rules(monkeypatch, [hit])
    assert red_flag_check(STATE, CONFIG) == {"flags": [hit]}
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
    assert writes[0] == ("audit", ("thread-123", [hit], "0.3"))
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
    assert nodes.get_ruleset().version == "0.3"
