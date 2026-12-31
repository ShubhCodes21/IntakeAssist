"""store.py against the real local Postgres. Each test removes only its own rows."""

import uuid

import psycopg
import pytest

from intakeassist import store
from intakeassist.config import get_settings
from intakeassist.db import close_pool
from intakeassist.state import RedFlagHit

pytestmark = pytest.mark.db


@pytest.fixture
def conn():
    try:
        c = psycopg.connect(get_settings().database_url, connect_timeout=2, autocommit=True)
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    with c:
        yield c
    close_pool()


@pytest.fixture
def thread_id(conn):
    tid = f"test-{uuid.uuid4()}"
    yield tid
    for table in ("red_flag_audit", "intake_queue", "doctor_reviews"):
        conn.execute(f"DELETE FROM {table} WHERE thread_id = %s", (tid,))


def test_record_red_flags(conn, thread_id):
    hit = RedFlagHit(
        rule_id="RF02_STROKE_FAST", rule_name="x", matched_phrase="muh tedha",
        message_key="emergency", turn=2,
    )  # fmt: skip
    store.record_red_flags(thread_id, [hit], "0.3")
    row = conn.execute(
        "SELECT rule_id, matched_phrase, turn, rules_version FROM red_flag_audit "
        "WHERE thread_id = %s",
        (thread_id,),
    ).fetchone()
    assert row == ("RF02_STROKE_FAST", "muh tedha", 2, "0.3")


def test_queue_pin_is_sticky(conn, thread_id):
    store.upsert_queue(thread_id, "SYN-001", "urgent", pinned=True)
    store.upsert_queue(thread_id, None, "completed")
    row = conn.execute(
        "SELECT patient_id, status, pinned FROM intake_queue WHERE thread_id = %s",
        (thread_id,),
    ).fetchone()
    assert row == ("SYN-001", "completed", True)


def test_save_doctor_review_upserts(conn, thread_id):
    store.save_doctor_review(thread_id, "draft", "final 1", "diff 1")
    store.save_doctor_review(thread_id, "draft", "final 2", "diff 2")
    rows = conn.execute(
        "SELECT final_summary, diff FROM doctor_reviews WHERE thread_id = %s", (thread_id,)
    ).fetchall()
    assert rows == [("final 2", "diff 2")]


# --- Task 13: owner isolation, today's spend and sessions, old demo chats ----------------


@pytest.fixture
def rows(conn):
    """Thread ids created by a test, removed afterwards (and llm_usage ids)."""
    made = {"threads": [], "usage": []}
    yield made
    for tid in made["threads"]:
        for table in ("red_flag_audit", "intake_queue", "doctor_reviews"):
            conn.execute(f"DELETE FROM {table} WHERE thread_id = %s", (tid,))
    for uid in made["usage"]:
        conn.execute("DELETE FROM llm_usage WHERE id = %s", (uid,))


def _thread(rows, owner, age_hours=0, conn=None):
    tid = f"test-{uuid.uuid4()}"
    rows["threads"].append(tid)
    store.upsert_queue(tid, None, "in_progress", owner_id=owner)
    if age_hours:
        conn.execute(
            "UPDATE intake_queue SET created_at = now() - make_interval(hours => %s) "
            "WHERE thread_id = %s",
            (age_hours, tid),
        )
    return tid


def test_queue_isolation_by_owner(conn, rows):
    alice, bob = f"alice-{uuid.uuid4().hex}", f"bob-{uuid.uuid4().hex}"
    a = _thread(rows, alice)
    b = _thread(rows, bob)
    ex = _thread(rows, store.EXAMPLE_OWNER)
    seen = {r["thread_id"] for r in store.list_queue(500, only_owner=True, owner_id=alice)}
    assert a in seen and ex in seen and b not in seen
    seen = {r["thread_id"] for r in store.list_queue(500, only_owner=True, owner_id=None)}
    assert ex in seen and a not in seen and b not in seen
    seen = {r["thread_id"] for r in store.list_queue(500)}  # outside demo mode: all
    assert {a, b, ex} <= seen
    assert store.queue_owner(a) == (True, alice) and store.queue_owner("nope") == (False, None)


def test_owner_is_set_once_and_kept(conn, rows):
    tid = _thread(rows, "owner-one-1234")
    store.upsert_queue(tid, None, "urgent", pinned=True)  # a node update has no owner
    store.upsert_queue(tid, None, "urgent", owner_id="someone-else-99")
    assert store.queue_owner(tid) == (True, "owner-one-1234")


def test_spend_and_sessions_today(conn, rows):
    spend0, sessions0 = store.spend_today(), store.sessions_today()
    store.record_llm_usage("claude-haiku-5-5", 1000, 100, 0.25)
    rows["usage"].append(conn.execute("SELECT max(id) FROM llm_usage").fetchone()[0])
    assert store.spend_today() == pytest.approx(spend0 + 0.25)
    _thread(rows, f"visitor-{uuid.uuid4().hex}")
    _thread(rows, store.EXAMPLE_OWNER)  # examples don't count
    _thread(rows, None)  # chats outside demo mode don't count
    assert store.sessions_today() == sessions0 + 1


def test_old_demo_threads_and_delete(conn, rows):
    old = _thread(rows, f"visitor-{uuid.uuid4().hex}", age_hours=25, conn=conn)
    new = _thread(rows, f"visitor-{uuid.uuid4().hex}")
    old_example = _thread(rows, store.EXAMPLE_OWNER, age_hours=48, conn=conn)
    old_local = _thread(rows, None, age_hours=48, conn=conn)
    found = set(store.old_demo_threads(24))
    assert old in found and not {new, old_example, old_local} & found
    store.delete_demo_rows([old])
    assert store.queue_owner(old) == (False, None)
    assert store.queue_owner(new)[0] and store.queue_owner(old_example)[0]


def test_queue_order_urgent_then_priority_then_rest_and_priority_is_sticky(conn, rows):
    owner = f"order-{uuid.uuid4().hex}"
    routine = _thread(rows, owner)
    prio = _thread(rows, owner)
    store.upsert_queue(prio, None, "in_progress", priority_reason="Headache with known high BP")
    urgent = _thread(rows, owner)
    store.upsert_queue(urgent, None, "urgent", pinned=True)
    store.upsert_queue(prio, None, "awaiting_doctor")  # a later update without a reason
    got = [r for r in store.list_queue(500, only_owner=True, owner_id=owner)
           if r["owner_id"] == owner]  # fmt: skip
    assert [r["thread_id"] for r in got] == [urgent, prio, routine]
    assert got[1]["priority_level"] == "priority"
    assert got[1]["priority_reason"] == "Headache with known high BP"
    assert got[2]["priority_level"] is None


def test_a_new_priority_reason_list_replaces_the_old_one(conn, rows):
    owner = f"reasons-{uuid.uuid4().hex}"
    tid = _thread(rows, owner)
    store.upsert_queue(tid, None, "in_progress", priority_reason="Headache with known BP problem")
    both = "Headache with known BP problem; Breathlessness on exertion"
    store.upsert_queue(tid, None, "in_progress", priority_reason=both)
    store.upsert_queue(tid, None, "awaiting_doctor")
    got = [r for r in store.list_queue(500, only_owner=True, owner_id=owner)
           if r["thread_id"] == tid]  # fmt: skip
    assert got[0]["priority_reason"] == both and got[0]["priority_level"] == "priority"
