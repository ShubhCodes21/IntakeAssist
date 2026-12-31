"""doctor_review: interrupt/resume in a one-node test graph (in-memory checkpointer)."""

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from intakeassist import store
from intakeassist.nodes import doctor_review
from intakeassist.state import IntakeState, Status

DRAFT = "Intake summary\nAge: 34\nNote: fever for 2 days.\n"


@pytest.fixture
def writes(monkeypatch):
    calls = []
    monkeypatch.setattr(store, "save_doctor_review", lambda *a: calls.append(("review", a)))
    monkeypatch.setattr(store, "upsert_queue", lambda *a, **k: calls.append(("queue", a)))
    return calls


@pytest.fixture
def app():
    g = StateGraph(IntakeState)
    g.add_node("doctor_review", doctor_review)
    g.add_edge(START, "doctor_review")
    g.add_edge("doctor_review", END)
    return g.compile(checkpointer=InMemorySaver())


CONFIG = {"configurable": {"thread_id": "review-1"}}


def _start(app):
    return app.invoke({"draft_summary": DRAFT, "patient_id": "SYN-002"}, CONFIG)


def test_pauses_with_the_draft_and_writes_nothing_yet(app, writes):
    out = _start(app)
    (pending,) = out["__interrupt__"]
    assert pending.value == {"type": "doctor_review", "draft_summary": DRAFT}
    assert writes == []
    assert app.get_state(CONFIG).next == ("doctor_review",)


def test_resume_with_edit_stores_final_and_diff(app, writes):
    _start(app)
    final = DRAFT.replace("2 days", "3 days")
    out = app.invoke(Command(resume=final), CONFIG)
    assert out["final_summary"] == final.strip()
    assert out["status"] == Status.COMPLETED
    assert "-Note: fever for 2 days." in out["summary_diff"]
    assert "+Note: fever for 3 days." in out["summary_diff"]
    kind, (thread_id, draft, stored_final, diff) = writes[0]
    assert (kind, thread_id, draft, stored_final) == ("review", "review-1", DRAFT, final.strip())
    assert diff == out["summary_diff"]
    assert writes[1] == ("queue", ("review-1", "SYN-002", "completed"))


def test_resume_with_dict(app, writes):
    _start(app)
    out = app.invoke(Command(resume={"final_summary": "Edited."}), CONFIG)
    assert out["final_summary"] == "Edited."


@pytest.mark.parametrize("empty", ["", "   "])  # None / {} are not valid LangGraph resumes
def test_empty_resume_means_approved_as_drafted(empty, app, writes):
    _start(app)
    out = app.invoke(Command(resume=empty), CONFIG)
    assert out["final_summary"] == DRAFT
    assert out["summary_diff"] == ""


def test_diff_keeps_lines_apart_when_the_last_line_has_no_newline(app, writes):
    # Seen in the Task 12 UI: "-No red flags.+No red flags." on one diff line.
    config = {"configurable": {"thread_id": "review-2"}}
    app.invoke({"draft_summary": "Line 1.\nNo red flags.", "patient_id": "SYN-002"}, config)
    out = app.invoke(Command(resume="Line 1.\nNo red flags.\nDoctor: check BP."), config)
    lines = out["summary_diff"].splitlines()
    assert "+Doctor: check BP." in lines
    assert " No red flags." in lines  # unchanged line, kept on its own
    assert not any(line.startswith("-") and "+" in line for line in lines)
