"""FastAPI endpoints with TestClient. LLM scripted; store writes recorded, except the
last test, which runs the real app (Postgres checkpointer + tables, marked `db`)."""

from __future__ import annotations

from datetime import UTC, datetime

import psycopg
import pytest
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver
from test_e2e import NORMAL_ASKS, NORMAL_EXTRACTS, NORMAL_PATIENT, NOTE, ScriptedLLM, use

from intakeassist import store
from intakeassist.api import create_app
from intakeassist.config import get_settings
from intakeassist.db import make_serializer
from intakeassist.graph import build_graph
from intakeassist.nodes import CLOSING, get_ruleset


@pytest.fixture
def writes(monkeypatch):
    calls: list[tuple] = []
    monkeypatch.setattr(store, "record_red_flags", lambda *a: calls.append(("audit", *a)))
    monkeypatch.setattr(
        store, "upsert_queue", lambda *a, **k: calls.append(("queue", *a, k.get("pinned", False)))
    )
    monkeypatch.setattr(store, "save_doctor_review", lambda *a: calls.append(("review", *a)))
    return calls


@pytest.fixture
def client(writes):
    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    with TestClient(create_app(memory_graph)) as c:
        yield c


def start(client, patient_id="SYN-005"):
    r = client.post("/sessions", json={"patient_id": patient_id})
    assert r.status_code == 201
    return r.json()["thread_id"]


def send(client, tid, text):
    return client.post(f"/sessions/{tid}/messages", json={"text": text})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_session(client, writes):
    r = client.post("/sessions", json={"patient_id": "SYN-005"})
    body = r.json()
    assert r.status_code == 201 and body["patient_id"] == "SYN-005"
    assert body["status"] == "in_progress"
    assert writes == [("queue", body["thread_id"], "SYN-005", "in_progress", False)]
    view = client.get(f"/sessions/{body['thread_id']}").json()
    assert view["status"] == "in_progress" and view["messages"] == [] and view["turn_count"] == 0


def test_create_session_without_patient_id(client):
    for payload in ({}, None):
        r = (
            client.post("/sessions", json=payload)
            if payload is not None
            else client.post("/sessions")
        )
        assert r.status_code == 201 and r.json()["patient_id"] is None


@pytest.mark.parametrize("pid", ["P-001", "SYN-1", "syn-001", "Rahul Sharma", "SYN-0011"])
def test_only_synthetic_patient_ids(client, pid):
    assert client.post("/sessions", json={"patient_id": pid}).status_code == 422


def test_full_intake_through_the_api(client, writes):
    fake = use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
    tid = start(client)

    replies = [send(client, tid, text).json() for text in NORMAL_PATIENT]
    assert [r["reply"] for r in replies[:3]] == NORMAL_ASKS
    assert [r["turn_count"] for r in replies] == [1, 2, 3, 4]
    assert all(r["status"] == "in_progress" and not r["awaiting_review"] for r in replies[:3])
    last = replies[3]
    assert last["reply"] == CLOSING["en"] and last["awaiting_review"] is True
    assert last["status"] == "awaiting_doctor"

    view = client.get(f"/sessions/{tid}").json()
    assert [m["role"] for m in view["messages"]] == ["patient", "assistant"] * 4
    assert view["patient_history"]["medications"] == ["paracetamol (Dolo 650)"]
    assert view["draft_summary"].rstrip().endswith(NOTE) and view["awaiting_review"]
    assert view["patient_id"] == "SYN-005" and view["language"] == "en"

    # no more patient messages once the summary is written
    assert send(client, tid, "one more thing").status_code == 409

    r = client.post(f"/sessions/{tid}/review", json={"final_summary": "Edited."})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "completed" and body["final_summary"] == "Edited."
    assert "+Edited." in body["summary_diff"]
    assert writes[-1] == ("queue", tid, "SYN-005", "completed", False)
    assert ("review", tid, view["draft_summary"], "Edited.", body["summary_diff"]) in writes
    assert client.post(f"/sessions/{tid}/review", json={}).status_code == 409
    assert "temperature" not in str(fake.calls)


def test_review_with_empty_text_approves_draft(client):
    use(ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS))
    tid = start(client)
    for text in NORMAL_PATIENT:
        send(client, tid, text)
    draft = client.get(f"/sessions/{tid}").json()["draft_summary"]
    body = client.post(f"/sessions/{tid}/review", json={}).json()
    assert body["final_summary"] == draft and body["summary_diff"] == ""


def test_urgent_exit_through_the_api(client, writes):
    use(ScriptedLLM([{"chief_complaint": "muh tedha"}], []))
    tid = start(client, "SYN-017")
    r = send(client, tid, "papa ka muh tedha ho gaya hai").json()
    assert r["status"] == "urgent" and r["language"] == "hinglish"
    assert r["reply"] == get_ruleset().messages["emergency"].hinglish.strip()
    assert ("queue", tid, "SYN-017", "urgent", True) in writes
    view = client.get(f"/sessions/{tid}").json()
    assert view["flags"][0]["rule_id"] == "RF02_STROKE_FAST"
    assert send(client, tid, "hello?").status_code == 409
    assert client.post(f"/sessions/{tid}/review", json={}).status_code == 409


def test_guard_fallback_is_what_the_patient_gets(client):
    use(ScriptedLLM([{"chief_complaint": "headache"}], ["Take 2 tablets of Dolo 650."]))
    tid = start(client)
    r = send(client, tid, "I have a headache, what should I take?").json()
    assert r["reply"].startswith("I can only collect your details for the doctor.")


def test_unknown_session_is_404(client):
    assert client.get("/sessions/nope").status_code == 404
    assert send(client, "nope", "hi").status_code == 404
    assert client.post("/sessions/nope/review", json={}).status_code == 404


@pytest.mark.parametrize("text", ["", "   ", "x" * 2001])
def test_bad_message_is_422(client, text):
    tid = start(client)
    assert send(client, tid, text).status_code == 422


def test_review_before_summary_is_409(client):
    assert client.post(f"/sessions/{start(client)}/review", json={}).status_code == 409


def test_queue_lists_store_rows(client, monkeypatch):
    now = datetime(2026, 12, 30, tzinfo=UTC)
    rows = [
        {"thread_id": "a", "patient_id": "SYN-017", "status": "urgent", "pinned": True,
         "created_at": now, "updated_at": now},
        {"thread_id": "b", "patient_id": None, "status": "awaiting_doctor", "pinned": False,
         "created_at": now, "updated_at": now},
    ]  # fmt: skip
    seen = {}
    monkeypatch.setattr(
        store, "list_queue", lambda limit, **kw: seen.update(limit=limit, **kw) or rows
    )
    body = client.get("/queue?limit=7").json()
    assert [r["thread_id"] for r in body] == ["a", "b"] and body[0]["pinned"] is True
    assert seen == {"limit": 7, "only_owner": False, "owner_id": None}  # not demo mode


# --- the real app: Postgres checkpointer + tables ---------------------------------------


@pytest.mark.db
def test_real_app_on_postgres():
    try:
        conn = psycopg.connect(get_settings().database_url, connect_timeout=2, autocommit=True)
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    from intakeassist.api import app
    from intakeassist.db import close_pool, get_checkpointer

    tids: list[str] = []
    try:
        with TestClient(app) as c:
            use(ScriptedLLM(NORMAL_EXTRACTS + [{"chief_complaint": "muh tedha"}], NORMAL_ASKS))
            normal = start(c)
            urgent = start(c, "SYN-017")
            tids += [normal, urgent]
            for text in NORMAL_PATIENT:
                assert send(c, normal, text).status_code == 200
            assert send(c, urgent, "papa ka muh tedha ho gaya hai").json()["status"] == "urgent"

            queue = [q for q in c.get("/queue?limit=500").json() if q["thread_id"] in tids]
            assert [q["thread_id"] for q in queue] == [urgent, normal]  # pinned first
            assert [q["status"] for q in queue] == ["urgent", "awaiting_doctor"]

            body = c.post(f"/sessions/{normal}/review", json={"final_summary": "OK."}).json()
            assert body["status"] == "completed"
            assert c.get(f"/sessions/{normal}").json()["final_summary"] == "OK."
    finally:
        for tid in tids:
            for table in ("red_flag_audit", "intake_queue", "doctor_reviews"):
                conn.execute(f"DELETE FROM {table} WHERE thread_id = %s", (tid,))
            get_checkpointer().delete_thread(tid)
        conn.close()
        close_pool()
