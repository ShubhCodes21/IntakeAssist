"""Contract tests for graph.route_after_red_flags(state) (written by hand in graph.py).

Order (agreed 29 Dec 2026):
  1. any full (non-partial) hit                       -> "urgent_exit"
  2. a partial hit with an unasked probe question     -> "ask_followup"
  3. turn_count >= max_turns                          -> "summarize"
  4. missing required fields                          -> "ask_followup"
  5. required done and not wrapup_asked               -> "ask_followup" (wrap-up)
     otherwise                                        -> "summarize"

These fail until route_after_red_flags() exists. The function is looked up at call
time so each test fails on its own instead of the whole file failing to import.
"""

import pytest

from intakeassist import graph
from intakeassist.config import get_settings
from intakeassist.nodes import get_ruleset
from intakeassist.state import PatientHistory, RedFlagHit, missing_fields

RF01 = "RF01_CARDIAC_CHEST_PAIN"
MAX = get_settings().max_turns

DONE = dict(chief_complaint="c", onset="o", age=30, conditions=[], medications=[], allergies=[])


def route(state):
    return graph.route_after_red_flags(state)


def hit(rule_id=RF01, partial=False):
    return RedFlagHit(
        rule_id=rule_id, rule_name=rule_id, matched_phrase="x",
        message_key="emergency", turn=1, partial=partial,
    )  # fmt: skip


def all_probe_keys(rule_id=RF01):
    rule = next(r for r in get_ruleset().rules if r.id == rule_id)
    return [f"{rule_id}:{i}" for i in range(len(rule.probe_questions.en))]


def state(history=None, flags=(), asked=(), turn=1, wrapup=False):
    history = history or PatientHistory()
    return {
        "patient_history": history,
        "missing_fields": missing_fields(history),
        "flags": list(flags),
        "asked_probes": list(asked),
        "turn_count": turn,
        "wrapup_asked": wrapup,
    }


def test_max_turns_is_eight():
    assert MAX == 8


# --- 1. full hit ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "s",
    [
        state(flags=[hit()]),
        state(PatientHistory(**DONE), flags=[hit()], wrapup=True),
        state(flags=[hit(), hit("RF06_MENINGITIS", partial=True)], turn=MAX),
        state(flags=[hit("RF06_MENINGITIS", partial=True), hit("RF10_SUICIDE_SELF_HARM")]),
    ],
)
def test_full_hit_goes_to_urgent_exit(s):
    assert route(s) == "urgent_exit"


# --- 2. partial hit with an unasked probe --------------------------------------------


def test_partial_with_unasked_probe_asks():
    assert route(state(PatientHistory(**DONE), flags=[hit(partial=True)], wrapup=True)) == (
        "ask_followup"
    )


def test_partial_with_one_probe_left_asks():
    s = state(
        PatientHistory(**DONE), flags=[hit(partial=True)], asked=all_probe_keys()[:1], wrapup=True
    )
    assert route(s) == "ask_followup"


def test_unasked_probe_beats_turn_limit():
    assert route(state(flags=[hit(partial=True)], turn=MAX)) == "ask_followup"


def test_partial_with_all_probes_asked_falls_through():
    s = state(
        PatientHistory(**DONE), flags=[hit(partial=True)], asked=all_probe_keys(), wrapup=True
    )
    assert route(s) == "summarize"


# --- 3. turn limit -------------------------------------------------------------------


@pytest.mark.parametrize("turn", [MAX, MAX + 1])
def test_turn_limit_summarizes_even_with_missing_fields(turn):
    assert route(state(turn=turn)) == "summarize"


def test_turn_limit_summarizes_before_wrapup():
    assert route(state(PatientHistory(**DONE), turn=MAX)) == "summarize"


# --- 4. missing required fields ------------------------------------------------------


def test_missing_required_asks():
    assert route(state(PatientHistory(chief_complaint="c"), turn=MAX - 1)) == "ask_followup"


def test_50_plus_without_vaccinations_asks():
    h = PatientHistory(**{**DONE, "age": 60})
    assert route(state(h, wrapup=True)) == "ask_followup"


# --- 5. wrap-up ----------------------------------------------------------------------


def test_required_done_wrapup_not_asked_asks():
    assert route(state(PatientHistory(**DONE))) == "ask_followup"


def test_required_done_wrapup_asked_summarizes():
    assert route(state(PatientHistory(**DONE), wrapup=True)) == "summarize"


def test_wrapup_asked_even_with_optional_missing_summarizes():
    h = PatientHistory(**DONE)
    assert h.duration is None and h.location is None
    assert route(state(h, wrapup=True)) == "summarize"


# --- defaults --------------------------------------------------------------------------


def test_fresh_state_asks():
    assert route({"turn_count": 0}) == "ask_followup"


def test_missing_wrapup_key_counts_as_not_asked():
    s = state(PatientHistory(**DONE))
    del s["wrapup_asked"]
    assert route(s) == "ask_followup"
