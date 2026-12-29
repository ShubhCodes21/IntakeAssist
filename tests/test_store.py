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
