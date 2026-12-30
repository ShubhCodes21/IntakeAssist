"""Writes from graph nodes to the app tables (red_flag_audit, intake_queue,
doctor_reviews). Nodes call these through the module (`store.x(...)`) so unit tests
can replace them; the `db` tests exercise the real SQL.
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


def upsert_queue(
    thread_id: str, patient_id: str | None, status: str, *, pinned: bool = False
) -> None:
    """Create or update the queue row. Pinning is sticky: an urgent case stays pinned."""
    with _pool().connection() as conn:
        conn.execute(
            """
            INSERT INTO intake_queue (thread_id, patient_id, status, pinned)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (thread_id) DO UPDATE
               SET status = EXCLUDED.status,
                   patient_id = COALESCE(EXCLUDED.patient_id, intake_queue.patient_id),
                   pinned = intake_queue.pinned OR EXCLUDED.pinned,
                   updated_at = now()
            """,
            (thread_id, patient_id, status, pinned),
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


def list_queue(limit: int = 100) -> list[dict]:
    """Queue rows for the doctor: pinned (urgent) first, then oldest first."""
    from psycopg.rows import dict_row

    limit = max(1, min(int(limit), 500))
    with _pool().connection() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT thread_id, patient_id, status, pinned, created_at, updated_at
              FROM intake_queue
             ORDER BY pinned DESC, created_at ASC
             LIMIT %s
            """,
            (limit,),
        )
        return cur.fetchall()
