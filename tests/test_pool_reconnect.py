"""Neon drops open connections when its compute suspends (after 5 idle minutes). The
app's pool must replace a dead connection instead of failing the next request.

The `db` test kills ONLY this pool's own backends (pids read from the pool's
connections) with pg_terminate_backend, then checks that the next API request (a store
query) and the next checkpoint read both succeed. No LLM calls."""

from __future__ import annotations

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool

from intakeassist import db, store
from intakeassist.api import create_app
from intakeassist.config import get_settings


def test_pool_checks_connections_and_closes_idle_ones():
    pool = db.make_pool("postgresql://unused@localhost:1/x", open=False)
    assert pool._check == ConnectionPool.check_connection
    assert pool.max_idle == db.POOL_MAX_IDLE_SECONDS < 5 * 60
    assert pool.min_size == 0  # nothing held open while the app is idle


def test_checkpointer_uses_the_app_pool():
    pool = db.make_pool("postgresql://unused@localhost:1/x", open=False)
    db._pool, old = pool, db._pool
    try:
        assert db.get_checkpointer().conn is pool
    finally:
        db._pool = old


@pytest.fixture
def database_url():
    url = get_settings().database_url
    try:
        with psycopg.connect(url, connect_timeout=2):
            pass
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    return url


def _pool_pids(pool: ConnectionPool) -> set[int]:
    """Backend pids of every connection the pool holds right now (all checked out at
    once, so each is a different one), handed back afterwards."""
    n = pool.get_stats().get("pool_available", 0)
    conns = [pool.getconn() for _ in range(n)]
    try:
        return {c.info.backend_pid for c in conns}
    finally:
        for c in conns:
            pool.putconn(c)


@pytest.mark.db
def test_next_request_and_checkpoint_read_survive_killed_connections(database_url):
    with TestClient(create_app()) as client:
        tid = client.post("/sessions", json={"patient_id": "SYN-001"}).json()["thread_id"]
        try:
            assert client.get(f"/sessions/{tid}").status_code == 200
            pool = db.get_pool()
            pids = _pool_pids(pool)
            assert pids, "the pool should hold a connection right after use"

            with psycopg.connect(database_url, autocommit=True) as admin:
                killed = admin.execute(
                    "SELECT count(*) FROM (SELECT pg_terminate_backend(pid) FROM "
                    "pg_stat_activity WHERE pid = ANY(%s)) t",
                    (list(pids),),
                ).fetchone()[0]
                assert killed == len(pids)
                left = admin.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE pid = ANY(%s)", (list(pids),)
                ).fetchone()[0]
                assert left == 0

            # The next API request (store query) and checkpoint read both succeed.
            r = client.get("/queue")
            assert r.status_code == 200 and tid in {i["thread_id"] for i in r.json()}
            graph = client.app.state.graph
            state = graph.get_state({"configurable": {"thread_id": tid}})
            assert state.values["patient_id"] == "SYN-001"
            assert client.get(f"/sessions/{tid}").status_code == 200
            assert not (_pool_pids(pool) & pids)  # dead connections were replaced
        finally:
            client.app.state.graph.checkpointer.delete_thread(tid)
            store.delete_demo_rows([tid])
