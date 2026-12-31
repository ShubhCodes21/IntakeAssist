"""Writes from graph nodes to the app tables (red_flag_audit, intake_queue,
doctor_reviews), and the public demo's usage, limits and cleanup (Task 13). Callers go
through the module (`store.x(...)`) so unit tests can replace them; the `db` tests
exercise the real SQL.
"""

from __future__ import annotations

from collections.abc import Iterable

from intakeassist.state import RedFlagHit


def _pool():
    from intakeassist.db import get_pool

    return get_pool()


def record_red_flags(thread_id: str, hits: Iterable[RedFlagHit], rules_version: str) -> None:
    rows = [(thread_id, h.rule_id, h.matched_phrase, h.turn, rules_version) for h in hits]
    if not rows:
        return
    with _pool().connection() as conn, conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO red_flag_audit (thread_id, rule_id, matched_phrase, turn, rules_version)
            VALUES (%s, %s, %s, %s, %s)
            """,
            rows,
        )


EXAMPLE_OWNER = "example"  # the seeded synthetic examples every demo visitor sees

# Start of today in India time, as a timestamptz (the demo's day for limits).
_TODAY_IST = "(date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') AT TIME ZONE 'Asia/Kolkata')"


def upsert_queue(
    thread_id: str,
    patient_id: str | None,
    status: str,
    *,
    pinned: bool = False,
    owner_id: str | None = None,
    priority_reason: str | None = None,
) -> None:
    """Create or update the queue row. Pinning is sticky: an urgent case stays pinned.
    The owner is set when the row is created and never changes. A priority reason
    (Task 15b) is sticky too: once set, later updates without one keep it; the caller
    passes the full list of reasons (old ones included) when a new one appears."""
    level = "priority" if priority_reason else None
    with _pool().connection() as conn:
        conn.execute(
            """
            INSERT INTO intake_queue
                   (thread_id, patient_id, status, pinned, owner_id,
                    priority_level, priority_reason)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (thread_id) DO UPDATE
               SET status = EXCLUDED.status,
                   patient_id = COALESCE(EXCLUDED.patient_id, intake_queue.patient_id),
                   pinned = intake_queue.pinned OR EXCLUDED.pinned,
                   owner_id = COALESCE(intake_queue.owner_id, EXCLUDED.owner_id),
                   priority_level = COALESCE(intake_queue.priority_level,
                                             EXCLUDED.priority_level),
                   priority_reason = COALESCE(EXCLUDED.priority_reason,
                                              intake_queue.priority_reason),
                   updated_at = now()
            """,
            (thread_id, patient_id, status, pinned, owner_id, level, priority_reason),
        )


def save_doctor_review(thread_id: str, draft: str, final: str, diff: str) -> None:
    with _pool().connection() as conn:
        conn.execute(
            """
            INSERT INTO doctor_reviews (thread_id, draft_summary, final_summary, diff)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (thread_id) DO UPDATE
               SET draft_summary = EXCLUDED.draft_summary,
                   final_summary = EXCLUDED.final_summary,
                   diff = EXCLUDED.diff,
                   reviewed_at = now()
            """,
            (thread_id, draft, final, diff),
        )


def list_queue(limit: int = 100, *, only_owner: bool = False, owner_id: str | None = None):
    """Queue rows for the doctor: pinned (urgent) first, then priority, then the rest;
    oldest first within each.

    only_owner (demo mode): just the seeded examples plus `owner_id`'s own chats; with no
    owner id, just the examples."""
    from psycopg.rows import dict_row

    limit = max(1, min(int(limit), 500))
    where, params = "", [limit]
    if only_owner:
        where = "WHERE owner_id = %s OR owner_id = %s"
        params = [EXAMPLE_OWNER, owner_id or EXAMPLE_OWNER, limit]
    with _pool().connection() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            f"""
            SELECT thread_id, patient_id, status, pinned, owner_id, priority_level,
                   priority_reason, created_at, updated_at
              FROM intake_queue
              {where}
             ORDER BY pinned DESC, (priority_level IS NOT NULL) DESC, created_at ASC
             LIMIT %s
            """,  # noqa: S608 (where is one of two fixed strings; values are parameters)
            params,
        )
        return cur.fetchall()


def queue_owner(thread_id: str) -> tuple[bool, str | None]:
    """(found, owner_id) of a queue row."""
    with _pool().connection() as conn:
        row = conn.execute(
            "SELECT owner_id FROM intake_queue WHERE thread_id = %s", (thread_id,)
        ).fetchone()
    return (False, None) if row is None else (True, row["owner_id"])


# --- public demo: usage, limits, cleanup (Task 13) ------------------------------------


def record_llm_usage(model: str, input_tokens: int, output_tokens: int, usd: float) -> None:
    with _pool().connection() as conn:
        conn.execute(
            "INSERT INTO llm_usage (model, input_tokens, output_tokens, usd)"
            " VALUES (%s, %s, %s, %s)",
            (model, input_tokens, output_tokens, usd),
        )


def spend_today() -> float:
    """USD spent on uncached LLM calls since midnight India time."""
    with _pool().connection() as conn:
        row = conn.execute(
            f"SELECT COALESCE(SUM(usd), 0) AS usd FROM llm_usage WHERE created_at >= {_TODAY_IST}"  # noqa: S608
        ).fetchone()
    return float(row["usd"])


def sessions_today() -> int:
    """Demo chats started since midnight India time (seeded examples not counted)."""
    with _pool().connection() as conn:
        row = conn.execute(
            f"""
            SELECT COUNT(*) AS n FROM intake_queue
             WHERE owner_id IS NOT NULL AND owner_id <> %s AND created_at >= {_TODAY_IST}
            """,  # noqa: S608
            (EXAMPLE_OWNER,),
        ).fetchone()
    return int(row["n"])


def old_demo_threads(max_age_hours: int) -> list[str]:
    """Demo chats (visitor-owned, not the examples) older than max_age_hours."""
    with _pool().connection() as conn:
        rows = conn.execute(
            """
            SELECT thread_id FROM intake_queue
             WHERE owner_id IS NOT NULL AND owner_id <> %s
               AND created_at < now() - make_interval(hours => %s)
            """,
            (EXAMPLE_OWNER, max_age_hours),
        ).fetchall()
    return [r["thread_id"] for r in rows]


def delete_demo_rows(thread_ids: list[str]) -> None:
    """Delete these chats' rows from the app tables (checkpoints are deleted by the
    caller through the checkpointer)."""
    if not thread_ids:
        return
    with _pool().connection() as conn:
        for table in ("red_flag_audit", "doctor_reviews", "intake_queue"):
            conn.execute(
                f"DELETE FROM {table} WHERE thread_id = ANY(%s)",  # noqa: S608 (fixed names)
                (thread_ids,),
            )
