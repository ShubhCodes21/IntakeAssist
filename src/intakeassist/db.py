"""Postgres connection pool and the LangGraph checkpointer.

The checkpointer stores each intake conversation's graph state in Postgres, keyed
by `thread_id` (= the intake session UUID), so a chat survives an interrupt
(waiting for the patient or the doctor) and an app restart.

Usage at app start (FastAPI lifespan, Task 8):
    init_checkpointer()            # opens the pool, runs PostgresSaver.setup() once
    app = build_graph().compile(checkpointer=get_checkpointer())
    ...
    close_pool()                   # at shutdown
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from intakeassist.config import get_settings
from intakeassist.state import Language, PatientHistory, RedFlagHit, Status

# Connection settings required by PostgresSaver (same as its from_conn_string):
# autocommit so each checkpoint write commits; prepare_threshold=0 disables
# server-side prepared statements (safe with poolers); dict_row rows.
CONNECTION_KWARGS: dict[str, Any] = {
    "autocommit": True,
    "prepare_threshold": 0,
    "row_factory": dict_row,
}

# Our own types that appear in IntakeState. Deserialisation is limited to
# LangGraph's built-in safe types plus these (strict mode), instead of the
# library default of allowing any importable type.
STATE_TYPES = (PatientHistory, RedFlagHit, Language, Status)

_pool: ConnectionPool | None = None

# Neon suspends its compute after 5 idle minutes and drops open connections. So:
# - every connection is checked (a cheap round trip) before the pool hands it out,
#   and a dead one is replaced, so the first request after a sleep still works;
# - the pool keeps no connection open when idle (min_size 0) and closes idle ones
#   after POOL_MAX_IDLE_SECONDS (< 5 min), so an idle app sends nothing to Neon.
#   psycopg_pool closes ONE unused connection per max_idle period, so a full pool
#   (db_pool_max_size = 5) is empty at most 5 x 60 s after the last request.
POOL_MIN_SIZE = 0
POOL_MAX_IDLE_SECONDS = 60.0

INIT_SQL_DIR = Path(__file__).resolve().parents[2] / "db" / "init"


def make_pool(
    conninfo: str | None = None,
    *,
    min_size: int = POOL_MIN_SIZE,
    max_size: int | None = None,
    open: bool = True,
) -> ConnectionPool:
    """Create a new connection pool (DATABASE_URL and max size from settings by default).
    Connections are checked before use and closed after POOL_MAX_IDLE_SECONDS idle."""
    settings = get_settings()
    return ConnectionPool(
        conninfo or settings.database_url,
        min_size=min_size,
        max_size=max_size or settings.db_pool_max_size,
        kwargs=dict(CONNECTION_KWARGS),
        check=ConnectionPool.check_connection,
        max_idle=POOL_MAX_IDLE_SECONDS,
        open=open,
    )


def get_pool() -> ConnectionPool:
    """The app-wide pool, created on first use."""
    global _pool
    if _pool is None:
        _pool = make_pool()
    return _pool


def close_pool() -> None:
    """Close the app-wide pool (app shutdown, tests)."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def make_serializer() -> JsonPlusSerializer:
    return JsonPlusSerializer(allowed_msgpack_modules=None).with_msgpack_allowlist(STATE_TYPES)


def get_checkpointer(pool: ConnectionPool | None = None) -> PostgresSaver:
    """A PostgresSaver on the given pool (default: the app-wide pool, the same one
    store.py uses, so it gets the same connection check)."""
    return PostgresSaver(pool or get_pool(), serde=make_serializer())


def run_init_sql(pool: ConnectionPool | None = None) -> list[str]:
    """Run every db/init/*.sql file in order (all idempotent: IF NOT EXISTS). Lets a
    fresh hosted database (Neon) or an existing local volume get the app's tables at
    startup. Returns the file names run."""
    files = sorted(INIT_SQL_DIR.glob("*.sql"))
    with (pool or get_pool()).connection() as conn:
        for path in files:
            conn.execute(path.read_text(encoding="utf-8"), prepare=False)  # several statements
    return [f.name for f in files]


def init_checkpointer(pool: ConnectionPool | None = None) -> PostgresSaver:
    """Create the checkpoint tables if needed. Call once at app start."""
    saver = get_checkpointer(pool)
    saver.setup()
    return saver
