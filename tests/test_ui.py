"""Streamlit pages with AppTest; the HTTP client is faked (no API, no LLM)."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from intakeassist.ui import client, style

UI = Path(__file__).resolve().parents[1] / "src" / "intakeassist" / "ui"
TIMEOUT = 30


def session(status="in_progress", awaiting=False, messages=(), flags=(), draft=None,
            final=None, diff=None):  # fmt: skip
    return {
        "thread_id": "t-1", "patient_id": "SYN-005", "status": status, "language": "en",
        "turn_count": len(messages), "messages": list(messages),
        "patient_history": {"age": 34, "chief_complaint": "cough"}, "missing_fields": [],
        "flags": list(flags), "asked_probes": [],
        "draft_summary": draft, "final_summary": final, "summary_diff": diff,
        "awaiting_review": awaiting,
    }  # fmt: skip


class FakeApi:
    def __init__(self, monkeypatch, queue=(), sess=None):
        self.calls: list[tuple] = []
        self.queue, self.sess = list(queue), sess or session()
        for name in ("create_session", "send_message", "get_session", "get_queue", "review"):
            monkeypatch.setattr(client, name, getattr(self, name))

    def create_session(self, base, patient_id, owner=None):
        self.calls.append(("create", base, patient_id))
        return {"thread_id": "t-1", "patient_id": patient_id, "status": "in_progress"}

    def send_message(self, base, tid, text, owner=None):
        self.calls.append(("send", tid, text))
        self.sess["messages"] += [{"role": "patient", "text": text},
                                  {"role": "assistant", "text": "When did it start?"}]  # fmt: skip
        return {"reply": "When did it start?"}

    def get_session(self, base, tid, owner=None):
        self.calls.append(("get", tid))
        return self.sess

    def get_queue(self, base, owner=None):
        return self.queue

    def review(self, base, tid, text, owner=None):
        self.calls.append(("review", tid, text))
        return {"status": "completed", "final_summary": text, "summary_diff": "-a\n+b\n"}


def page(name):
    return AppTest.from_file(str(UI / name), default_timeout=TIMEOUT)


# --- app shell, banner, landing page ---------------------------------------------------


def test_app_opens_on_the_landing_page_with_the_banner(monkeypatch):
    FakeApi(monkeypatch)
    at = AppTest.from_file(str(UI / "app.py"), default_timeout=TIMEOUT).run()
    assert not at.exception
    assert at.title[0].value == "IntakeAssist"
    assert at.text_input[0].value == client.DEFAULT_API_URL
    html = " ".join(m.value for m in at.markdown)
    assert style.BANNER in html.replace("&#x27;", "'")
    labels = [b.label for b in at.button]
    assert "Patient chat" in labels and "Doctor queue" in labels
    assert labels.count("Use this message") == 4


@pytest.mark.parametrize("name", ["patient_chat.py", "doctor_queue.py"])
def test_banner_is_on_every_page(monkeypatch, name):
    FakeApi(monkeypatch)
    at = AppTest.from_file(str(UI / "app.py"), default_timeout=TIMEOUT).run()
    at.switch_page(name).run()
    assert not at.exception
    assert any("Demo with synthetic patients only" in m.value for m in at.markdown)


def test_banner_text_is_the_approved_text():
    assert style.BANNER == (
        "Demo with synthetic patients only. Not a medical service. Do not enter real "
        "health information. In an emergency call 108 or 112."
    )


def test_scenario_prefills_the_chat_and_sends_it_on_start(monkeypatch):
    api = FakeApi(monkeypatch)
    at = AppTest.from_file(str(UI / "app.py"), default_timeout=TIMEOUT).run()
    at.button(key="scenario-3").click().run()
    assert at.session_state["prefill"] == "Kal se seene me halka dard hai"
    at.switch_page("patient_chat.py").run()
    assert at.text_area[0].value == "Kal se seene me halka dard hai"
    assert not [c for c in api.calls if c[0] in ("create", "send")]  # nothing sent yet
    at.button(key="start").click().run()
    assert ("send", "t-1", "Kal se seene me halka dard hai") in api.calls
    assert "prefill" not in at.session_state


# --- patient chat -----------------------------------------------------------------------


def test_chat_start_and_send(monkeypatch):
    api = FakeApi(monkeypatch)
    at = page("patient_chat.py").run()
    assert not at.exception and len(at.chat_input) == 0  # nothing until a chat starts

    at.selectbox[0].set_value("SYN-005")
    at.button(key="start").click().run()
    assert ("create", client.DEFAULT_API_URL, "SYN-005") in api.calls
    assert at.session_state["thread_id"] == "t-1"

    at.chat_input[0].set_value("I have a cough").run()
    assert ("send", "t-1", "I have a cough") in api.calls
    texts = [m.markdown[0].value for m in at.chat_message]
    assert texts == ["I have a cough", "When did it start?"]
    assert [m.name for m in at.chat_message] == ["user", "assistant"]
    assert not at.chat_input[0].disabled
    assert at.caption[0].value == "question 1 of up to 8"
    assert any(m.value == ":blue-badge[EN]" for m in at.markdown)  # st.badge is Markdown


def test_language_chip_and_counter():
    assert style.language_label("hi") == "हिंदी" and style.language_label("hinglish") == "Hinglish"
    assert style.language_label(None) == "EN"
    msgs = [{"role": "patient", "text": "a"}, {"role": "assistant", "text": "q1"},
            {"role": "patient", "text": "b"}, {"role": "assistant", "text": "q2"},
            {"role": "patient", "text": "c"}, {"role": "assistant", "text": "q3"}]  # fmt: skip
    assert style.question_counter(msgs) == "question 3 of up to 8"
    assert style.question_counter(msgs * 5) == "question 8 of up to 8"


EMERGENCY = "Call 108 or 112 now. <b>not bold</b>"


@pytest.mark.parametrize(
    ("sess", "urgent"),
    [
        (session("urgent", messages=[{"role": "patient", "text": "papa ka muh tedha"},
                                     {"role": "assistant", "text": EMERGENCY}]), True),
        (session("awaiting_doctor", awaiting=True), False),
        (session("completed"), False),
    ],
)  # fmt: skip
def test_chat_input_closed_when_the_chat_ended(monkeypatch, sess, urgent):
    FakeApi(monkeypatch, sess=sess)
    at = page("patient_chat.py")
    at.session_state["thread_id"] = "t-1"
    at.run()
    assert not at.exception and at.chat_input[0].disabled
    assert at.chat_input[0].placeholder == "This chat has ended"
    panels = [m.value for m in at.markdown if "ia-urgent" in m.value]
    assert bool(panels) is urgent
    if urgent:
        assert "108 · 112" in panels[0]
        assert [m.markdown[0].value for m in at.chat_message] == ["papa ka muh tedha"]
        assert "&lt;b&gt;not bold&lt;/b&gt;" in panels[0]  # API text is escaped


def test_start_a_new_chat_clears_the_session(monkeypatch):
    FakeApi(monkeypatch)
    at = page("patient_chat.py")
    at.session_state["thread_id"] = "t-1"
    at.run()
    at.button(key="new_chat").click().run()
    assert "thread_id" not in at.session_state
    assert len(at.chat_input) == 0


def test_chat_shows_api_error(monkeypatch):
    def down(*a, **k):
        raise client.ApiError(0, "cannot reach the API")

    monkeypatch.setattr(client, "create_session", down)
    at = page("patient_chat.py").run()
    at.button(key="start").click().run()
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


def test_queue_cards_show_badge_age_complaint_language_and_time(monkeypatch):
    FakeApi(monkeypatch, queue=Q)
    at = page("doctor_queue.py").run()
    assert not at.exception
    badges = [m.value for m in at.markdown if "-badge[" in m.value]  # st.badge is Markdown
    assert badges[0] == ":red-badge[URGENT]"  # pinned case first
    assert ":gray-badge[Routine]" in badges and ":blue-badge[EN]" in badges
    md = " ".join(m.value for m in at.markdown)
    assert "**cough**" in md
    captions = " ".join(c.value for c in at.caption)
    assert "Age 34" in captions and "30 Dec, 14:30" in captions  # IST


@pytest.mark.parametrize(
    ("item", "sess", "kind"),
    [
        ({"pinned": True, "status": "urgent"}, None, "urgent"),
        ({"pinned": False, "status": "in_progress"},
         {"asked_probes": ["RF01_CARDIAC_CHEST_PAIN:0"], "flags": []}, "safety"),
        ({"pinned": False, "status": "in_progress"},
         {"asked_probes": [], "flags": [{"partial": True}]}, "safety"),
        ({"pinned": False, "status": "awaiting_doctor"},
         {"asked_probes": [], "flags": []}, "routine"),
    ],
)  # fmt: skip
def test_case_kind(item, sess, kind):
    assert style.case_kind(item, sess) == kind


def test_open_review_and_approve_shows_the_diff(monkeypatch):
    sess = session("awaiting_doctor", awaiting=True, draft="Draft text.",
                   flags=[{"rule_id": "RF01_CARDIAC_CHEST_PAIN", "rule_name": "Chest pain",
                           "matched_phrase": "chest pain", "turn": 1, "partial": True,
                           "message_key": "emergency"}])  # fmt: skip
    api = FakeApi(monkeypatch, queue=Q, sess=sess)
    at = page("doctor_queue.py").run()
    at.button(key="open-t-1").click().run()
    assert at.session_state["case"] == "t-1"
    assert "Partial match RF01_CARDIAC_CHEST_PAIN" in at.warning[0].value
    assert at.text_area[0].value == "Draft text."

    at.text_area[0].set_value("Final text.")
    at.button(key="approve").click().run()
    assert ("review", "t-1", "Final text.") in api.calls
    assert "completed" in at.success[0].value
    assert "+b" in at.code[0].value

    at.button(key="back").click().run()
    assert "case" not in at.session_state


def test_urgent_case_shows_red_flag(monkeypatch):
    sess = session("urgent", flags=[{"rule_id": "RF02_STROKE_FAST", "rule_name": "Stroke",
                                     "matched_phrase": "muh tedha", "turn": 1,
                                     "partial": False, "message_key": "emergency"}])  # fmt: skip
    FakeApi(monkeypatch, queue=Q[:1], sess=sess)
    at = page("doctor_queue.py")
    at.session_state["case"] = "u-1"
    at.run()
    assert "Red flag RF02_STROKE_FAST" in at.error[0].value
    assert len(at.text_area) == 0  # nothing to review


def test_completed_case_shows_final_and_diff(monkeypatch):
    sess = session("completed", final="Final.", diff="-Draft.\n+Final.\n")
    FakeApi(monkeypatch, queue=Q[1:], sess=sess)
    at = page("doctor_queue.py")
    at.session_state["case"] = "t-1"
    at.run()
    assert any(m.value == "Final." for m in at.markdown)

    assert "+Final." in at.code[0].value


def test_summary_markdown_keeps_line_breaks_but_not_in_the_table():
    text = (
        "Intake summary\nPatient: SYN-1\n\n| Field | Value |\n|---|---|\n| Age | 70 |\n\n"
        "Note:\nLine 1.\nLine 2."
    )
    assert style.summary_markdown(text).splitlines() == [
        "Intake summary  ", "Patient: SYN-1", "", "| Field | Value |", "|---|---|",
        "| Age | 70 |", "", "Note:  ", "Line 1.  ", "Line 2.",
    ]  # fmt: skip


def test_patient_text_is_escaped_in_card_markdown():
    assert style.md_escape("**x**") == "\\*\\*x\\*\\*"


def test_landing_text_states_what_was_reviewed():
    from intakeassist.ui.home import ABOUT

    assert ABOUT.endswith(
        "The bot never diagnoses, suggests medicines or gives doses. Its red-flag rules "
        "and the list of warning signs its AI check looks for were reviewed by a "
        "practising physician."
    )


def test_priority_card_and_review_show_the_reason(monkeypatch):
    q = [{**Q[1], "priority_level": "priority", "priority_reason": "Headache with known high BP"}]
    sess = session("awaiting_doctor", awaiting=True, draft="Draft.")
    sess["priority_reason"] = "Headache with known high BP"
    FakeApi(monkeypatch, queue=q, sess=sess)
    at = page("doctor_queue.py").run()
    md = [m.value for m in at.markdown]
    assert ":violet-badge[PRIORITY]" in md
    assert "**Priority:** Headache with known high BP" in md
    at.button(key="open-t-1").click().run()
    assert "**Priority for the doctor:** Headache with known high BP" in [
        m.value for m in at.markdown
    ]
