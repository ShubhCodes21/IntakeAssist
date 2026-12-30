"""Streamlit pages with AppTest; the HTTP client is faked (no API, no LLM)."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from intakeassist.ui import client

UI = Path(__file__).resolve().parents[1] / "src" / "intakeassist" / "ui"
TIMEOUT = 30


def session(status="in_progress", awaiting=False, messages=(), flags=(), draft=None,
            final=None, diff=None):  # fmt: skip
    return {
        "thread_id": "t-1", "patient_id": "SYN-005", "status": status, "language": "en",
        "turn_count": len(messages), "messages": list(messages),
        "patient_history": {"age": 34}, "missing_fields": [], "flags": list(flags),
        "draft_summary": draft, "final_summary": final, "summary_diff": diff,
        "awaiting_review": awaiting,
    }  # fmt: skip


class FakeApi:
    def __init__(self, monkeypatch, queue=(), sess=None):
        self.calls: list[tuple] = []
        self.queue, self.sess = list(queue), sess or session()
        for name in ("create_session", "send_message", "get_session", "get_queue", "review"):
            monkeypatch.setattr(client, name, getattr(self, name))

    def create_session(self, base, patient_id):
        self.calls.append(("create", base, patient_id))
        return {"thread_id": "t-1", "patient_id": patient_id, "status": "in_progress"}

    def send_message(self, base, tid, text):
        self.calls.append(("send", tid, text))
        self.sess["messages"] += [{"role": "patient", "text": text},
                                  {"role": "assistant", "text": "When did it start?"}]  # fmt: skip
        return {"reply": "When did it start?"}

    def get_session(self, base, tid):
        self.calls.append(("get", tid))
        return self.sess

    def get_queue(self, base):
        return self.queue

    def review(self, base, tid, text):
        self.calls.append(("review", tid, text))
        return {"status": "completed", "final_summary": text, "summary_diff": "-a\n+b\n"}


def page(name):
    return AppTest.from_file(str(UI / name), default_timeout=TIMEOUT)


# --- app shell ------------------------------------------------------------------------


def test_app_opens_on_patient_chat(monkeypatch):
    FakeApi(monkeypatch)
    at = AppTest.from_file(str(UI / "app.py"), default_timeout=TIMEOUT).run()
    assert not at.exception
    assert at.title[0].value == "Patient chat"
    assert at.text_input[0].value == client.DEFAULT_API_URL
    assert "synthetic" in at.sidebar.caption[0].value


# --- patient chat -----------------------------------------------------------------------


def test_chat_start_and_send(monkeypatch):
    api = FakeApi(monkeypatch)
    at = page("patient_chat.py").run()
    assert not at.exception and len(at.chat_input) == 0  # nothing until a session starts

    at.selectbox[0].set_value("SYN-005")
    at.button[0].click().run()
    assert ("create", client.DEFAULT_API_URL, "SYN-005") in api.calls
    assert at.session_state["thread_id"] == "t-1"

    at.chat_input[0].set_value("I have a cough").run()
    assert ("send", "t-1", "I have a cough") in api.calls
    texts = [m.markdown[0].value for m in at.chat_message]
    assert texts == ["I have a cough", "When did it start?"]
    assert [m.name for m in at.chat_message] == ["user", "assistant"]
    assert not at.chat_input[0].disabled


@pytest.mark.parametrize(
    ("sess", "urgent"),
    [
        (session("urgent", messages=[{"role": "assistant", "text": "Call 108 or 112"}]), True),
        (session("awaiting_doctor", awaiting=True), False),
        (session("completed"), False),
    ],
)
def test_chat_input_closed_when_intake_ended(monkeypatch, sess, urgent):
    FakeApi(monkeypatch, sess=sess)
    at = page("patient_chat.py")
    at.session_state["thread_id"] = "t-1"
    at.run()
    assert not at.exception and at.chat_input[0].disabled
    assert bool(at.error) is urgent


def test_chat_shows_api_error(monkeypatch):
    def down(*a, **k):
        raise client.ApiError(0, "cannot reach the API")

    monkeypatch.setattr(client, "create_session", down)
    at = page("patient_chat.py").run()
    at.button[0].click().run()
    assert "cannot reach the API" in at.error[0].value


# --- doctor queue + review --------------------------------------------------------------

Q = [
    {"thread_id": "u-1", "patient_id": "SYN-017", "status": "urgent", "pinned": True,
     "created_at": "2026-12-30T09:00:00+00:00", "updated_at": "2026-12-30T09:01:00+00:00"},
    {"thread_id": "t-1", "patient_id": "SYN-005", "status": "awaiting_doctor", "pinned": False,
     "created_at": "2026-12-30T08:00:00+00:00", "updated_at": "2026-12-30T08:10:00+00:00"},
]  # fmt: skip


def test_empty_queue(monkeypatch):
    FakeApi(monkeypatch, queue=[])
    at = page("doctor_queue.py").run()
    assert not at.exception and at.info[0].value == "The queue is empty."


def test_queue_review_and_approve(monkeypatch):
    sess = session("awaiting_doctor", awaiting=True, draft="Draft text.",
                   flags=[{"rule_id": "RF01_CARDIAC_CHEST_PAIN", "rule_name": "Chest pain",
                           "matched_phrase": "chest pain", "turn": 1, "partial": True,
                           "message_key": "emergency"}])  # fmt: skip
    api = FakeApi(monkeypatch, queue=Q, sess=sess)
    at = page("doctor_queue.py").run()
    assert not at.exception
    assert at.selectbox[0].value["thread_id"] == "u-1"  # pinned case first
    at.selectbox[0].set_value(Q[1]).run()
    assert ("get", "t-1") in api.calls
    assert "Partial match RF01_CARDIAC_CHEST_PAIN" in at.warning[0].value
    assert at.text_area[0].value == "Draft text."

    at.text_area[0].set_value("Final text.")
    next(b for b in at.button if b.label == "Approve").click().run()
    assert ("review", "t-1", "Final text.") in api.calls
    assert "completed" in at.success[0].value


def test_urgent_case_shows_red_flag(monkeypatch):
    sess = session("urgent", flags=[{"rule_id": "RF02_STROKE_FAST", "rule_name": "Stroke",
                                     "matched_phrase": "muh tedha", "turn": 1,
                                     "partial": False, "message_key": "emergency"}])  # fmt: skip
    FakeApi(monkeypatch, queue=Q[:1], sess=sess)
    at = page("doctor_queue.py").run()
    assert "Red flag RF02_STROKE_FAST" in at.error[0].value
    assert len(at.text_area) == 0  # nothing to review


def test_completed_case_shows_final_and_diff(monkeypatch):
    sess = session("completed", final="Final.", diff="-Draft.\n+Final.\n")
    FakeApi(monkeypatch, queue=Q[1:], sess=sess)
    at = page("doctor_queue.py").run()
    assert at.text_area[0].value == "Final." and at.text_area[0].disabled
    assert "+Final." in at.code[0].value
