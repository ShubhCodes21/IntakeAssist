"""Task 13: public demo mode — fail-closed config, access gate, spend / session caps,
visitor isolation, cleanup and usage recording. LLM mocked; no real API call."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest
from conftest import FakeLLM, text_response
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver
from streamlit.testing.v1 import AppTest

from intakeassist import api as api_module
from intakeassist import config, llm, preflight, store
from intakeassist.api import LIMIT_MESSAGE, cleanup_old_demo_chats, create_app
from intakeassist.config import DemoConfigError, Settings, demo_problems
from intakeassist.db import make_serializer
from intakeassist.graph import build_graph
from intakeassist.llm import CachedAnthropic

UI = Path(__file__).resolve().parents[1] / "src" / "intakeassist" / "ui"
CODE = "s3cret-code"
ALICE, BOB = "a" * 32, "b" * 32


def demo_env(monkeypatch, **extra):
    """Turn demo mode on through the environment, as the container does."""
    env = {"DEMO_MODE": "true", "DEMO_ACCESS_CODE": CODE, **extra}
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    config.get_settings.cache_clear()


@pytest.fixture(autouse=True)
def _fresh_settings():
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


# --- fail closed --------------------------------------------------------------------------


def settings(**kw) -> Settings:
    return Settings(_env_file=None, **kw)


def test_demo_problems():
    assert demo_problems(settings()) == []  # demo off: nothing to check
    assert demo_problems(settings(demo_mode=True, demo_access_code=CODE)) == []
    assert "DEMO_ACCESS_CODE is empty" in demo_problems(settings(demo_mode=True))[0]
    assert (
        "DEMO_ACCESS_CODE is empty"
        in demo_problems(settings(demo_mode=True, demo_access_code="   "))[0]
    )
    remote = "postgresql://u:p@ep-x.ap-southeast-1.aws.neon.tech/db"
    bad = demo_problems(settings(demo_mode=True, demo_access_code=CODE, database_url=remote))
    assert bad == ["DATABASE_URL for a remote database must include sslmode=require"]
    ok = settings(demo_mode=True, demo_access_code=CODE, database_url=remote + "?sslmode=require")
    assert demo_problems(ok) == []


def test_preflight_exit_code(monkeypatch, capsys):
    assert preflight.main() == 0
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("DEMO_ACCESS_CODE", "")
    config.get_settings.cache_clear()
    assert preflight.main() == 1
    assert "refusing to start" in capsys.readouterr().err


def test_api_refuses_to_start_without_a_code(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("DEMO_ACCESS_CODE", "")
    config.get_settings.cache_clear()
    with pytest.raises(DemoConfigError), TestClient(create_app(_memory_graph)):
        pass


# --- the API in demo mode ----------------------------------------------------------------


def _memory_graph():
    yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))


class DemoStore:
    """In-memory stand-ins for the store functions the API uses."""

    def __init__(self, monkeypatch, spend=0.0, sessions=0):
        self.rows: dict[str, dict] = {}
        self.spend, self.sessions = spend, sessions
        self.deleted: list[str] = []
        self.old: list[str] = []
        for name in ("upsert_queue", "list_queue", "queue_owner", "spend_today",
                     "sessions_today", "old_demo_threads", "delete_demo_rows"):  # fmt: skip
            monkeypatch.setattr(store, name, getattr(self, name))
        monkeypatch.setattr(store, "record_red_flags", lambda *a, **k: None)

    def upsert_queue(self, tid, pid, status, *, pinned=False, owner_id=None, priority_reason=None):
        now = datetime.now(UTC)
        row = self.rows.setdefault(tid, {"thread_id": tid, "owner_id": owner_id,
                                         "created_at": now, "pinned": False})  # fmt: skip
        row.update(patient_id=pid, status=status, updated_at=now,
                   pinned=row["pinned"] or pinned)  # fmt: skip

    def list_queue(self, limit=100, *, only_owner=False, owner_id=None):
        rows = list(self.rows.values())
        if only_owner:
            rows = [r for r in rows if r["owner_id"] in (store.EXAMPLE_OWNER, owner_id)]
        return rows[:limit]

    def queue_owner(self, tid):
        row = self.rows.get(tid)
        return (False, None) if row is None else (True, row["owner_id"])

    def spend_today(self):
        return self.spend

    def sessions_today(self):
        return self.sessions

    def old_demo_threads(self, hours):
        return list(self.old)

    def delete_demo_rows(self, tids):
        self.deleted += tids


@pytest.fixture
def demo(monkeypatch):
    demo_env(monkeypatch)
    fake_store = DemoStore(monkeypatch)
    fake = FakeLLM().respond_with(lambda call: text_response("When did it start?"))
    llm.set_llm(fake)
    with TestClient(create_app(_memory_graph)) as client:
        yield client, fake_store, fake


def start(client, owner):
    return client.post("/sessions", json={}, headers={"X-Owner-Id": owner})


def test_new_chat_needs_a_valid_owner_id(demo):
    client, _, _ = demo
    assert client.post("/sessions", json={}).status_code == 400
    assert start(client, "bad id!").status_code == 400
    assert start(client, ALICE).status_code == 201


@pytest.mark.parametrize(("spend", "sessions"), [(0.50, 0), (0.75, 0), (0.0, 40)])
def test_limit_reached_new_chat_gets_the_polite_message(demo, spend, sessions):
    client, fake_store, fake = demo
    fake_store.spend, fake_store.sessions = spend, sessions
    r = start(client, ALICE)
    assert r.status_code == 429 and r.json()["detail"] == LIMIT_MESSAGE
    assert fake.calls == [] and fake_store.rows == {}  # no LLM call, no chat created


def test_budget_reached_mid_chat_stops_before_any_llm_call(demo):
    client, fake_store, fake = demo
    tid = start(client, ALICE).json()["thread_id"]
    fake_store.spend = 0.50
    r = client.post(f"/sessions/{tid}/messages", json={"text": "I have a cough"},
                    headers={"X-Owner-Id": ALICE})  # fmt: skip
    assert r.status_code == 429 and r.json()["detail"] == LIMIT_MESSAGE
    assert fake.calls == [] and fake.classifier_calls == []


def test_budget_zero_blocks_everything(monkeypatch):
    demo_env(monkeypatch, DAILY_BUDGET_USD="0")
    DemoStore(monkeypatch)
    with TestClient(create_app(_memory_graph)) as client:
        assert start(client, ALICE).status_code == 429


def test_visitors_see_only_their_own_chats_and_the_examples(demo):
    client, fake_store, _ = demo
    alice = start(client, ALICE).json()["thread_id"]
    bob = start(client, BOB).json()["thread_id"]
    fake_store.upsert_queue("ex-1", "SYN-019", "awaiting_doctor", owner_id=store.EXAMPLE_OWNER)

    def queue(owner):
        rows = client.get("/queue", headers={"X-Owner-Id": owner} if owner else {}).json()
        return {r["thread_id"]: r["is_example"] for r in rows}

    assert queue(ALICE) == {alice: False, "ex-1": True}
    assert queue(BOB) == {bob: False, "ex-1": True}
    assert queue(None) == {"ex-1": True}  # no owner id: the examples only

    as_bob = {"X-Owner-Id": BOB}
    assert client.get(f"/sessions/{alice}", headers=as_bob).status_code == 404
    assert client.get(f"/sessions/{alice}").status_code == 404
    r = client.post(f"/sessions/{alice}/messages", json={"text": "hi"}, headers=as_bob)
    assert r.status_code == 404
    assert client.get(f"/sessions/{alice}", headers={"X-Owner-Id": ALICE}).status_code == 200


def test_examples_are_read_only(demo):
    client, fake_store, _ = demo
    fake_store.upsert_queue("ex-1", "SYN-019", "awaiting_doctor", owner_id=store.EXAMPLE_OWNER)
    as_bob = {"X-Owner-Id": BOB}
    r = client.post("/sessions/ex-1/messages", json={"text": "hi"}, headers=as_bob)
    assert r.status_code == 403
    assert client.post("/sessions/ex-1/review", json={}, headers=as_bob).status_code == 403


def test_outside_demo_mode_nothing_changes(monkeypatch):
    DemoStore(monkeypatch, spend=99.0, sessions=999)
    llm.set_llm(FakeLLM())
    with TestClient(create_app(_memory_graph)) as client:
        assert client.post("/sessions", json={}).status_code == 201  # no owner, no limits


def test_cleanup_deletes_old_demo_chats_and_their_checkpoints(monkeypatch):
    demo_env(monkeypatch)
    fake_store = DemoStore(monkeypatch)
    fake_store.old = ["t-old-1", "t-old-2"]
    deleted = []

    class Saver:
        def delete_thread(self, tid):
            deleted.append(tid)

    class Graph:
        checkpointer = Saver()

    assert cleanup_old_demo_chats(Graph()) == 2
    assert deleted == ["t-old-1", "t-old-2"] and fake_store.deleted == ["t-old-1", "t-old-2"]


def test_cleanup_runs_at_startup_in_demo_mode_only(monkeypatch):
    calls = []
    monkeypatch.setattr(api_module, "cleanup_old_demo_chats", lambda g: calls.append(g))
    DemoStore(monkeypatch)
    with TestClient(create_app(_memory_graph)):
        pass
    assert calls == []
    demo_env(monkeypatch)
    with TestClient(create_app(_memory_graph)):
        pass
    assert len(calls) == 1


# --- usage recording for the spend cap -------------------------------------------------


class _SDK:
    def __init__(self):
        self.messages, self.calls = self, 0

    def create(self, **request):
        self.calls += 1
        data = {"content": [{"type": "text", "text": "ok"}], "stop_reason": "end_turn",
                "usage": {"input_tokens": 1000, "output_tokens": 100}}  # fmt: skip

        class _Msg:
            def model_dump(self, **kwargs):
                return data

        return _Msg()


def test_every_uncached_call_is_recorded_with_its_cost(tmp_path):
    recorded = []
    client = CachedAnthropic(client=_SDK(), cache_dir=tmp_path,
                             on_usage=lambda *a: recorded.append(a))  # fmt: skip
    request = {"model": "claude-haiku-5-5", "max_tokens": 5, "system": "s",
               "messages": [{"role": "user", "content": "x"}]}  # fmt: skip
    client.create(**request)
    client.create(**request)  # cached: free, not recorded
    assert len(recorded) == 1
    model, tin, tout, usd = recorded[0]
    assert (model, tin, tout) == ("claude-haiku-5-5", 1000, 100)
    assert usd == pytest.approx(1000 * 0.10 / 1e6 + 100 * 0.50 / 1e6)


def test_get_llm_records_usage_only_in_demo_mode(monkeypatch):
    llm.set_llm(None)
    assert llm.get_llm().on_usage is None
    demo_env(monkeypatch)
    llm.set_llm(None)
    assert llm.get_llm().on_usage is store.record_llm_usage
    llm.set_llm(None)


def test_prices_come_from_the_settings(monkeypatch):
    monkeypatch.setenv("HAIKU_PRICE_INPUT", "1.0")
    config.get_settings.cache_clear()
    assert llm.cost_usd("claude-haiku-5-5", 1_000_000, 0)["input"] == pytest.approx(1.0)


# --- the UI in demo mode -------------------------------------------------------------------


def app_test():
    return AppTest.from_file(str(UI / "app.py"), default_timeout=30)


def test_ui_misconfigured_demo_shows_only_an_error(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("DEMO_ACCESS_CODE", "")
    config.get_settings.cache_clear()
    at = app_test().run()
    assert "cannot start" in at.error[0].value
    assert len(at.title) == 0 and len(at.text_input) == 0


def test_ui_gate_wrong_codes_lock_the_session(monkeypatch):
    demo_env(monkeypatch)
    at = app_test().run()
    assert len(at.title) == 0  # no page before the code
    assert at.text_input[0].label == "Access code"
    for i in range(5):
        at.text_input[0].set_value(f"wrong-{i}")
        at.button[0].click().run()
    assert at.session_state["access_tries"] == 5
    assert "locked" in at.error[0].value and len(at.text_input) == 0
    at.run()  # still locked on the next run
    assert "locked" in at.error[0].value and len(at.text_input) == 0


def test_ui_gate_right_code_opens_the_app_without_the_api_url_box(monkeypatch):
    demo_env(monkeypatch)
    at = app_test().run()
    at.text_input[0].set_value(CODE)
    at.button[0].click().run()
    assert at.session_state["access_ok"] is True
    assert at.title[0].value == "IntakeAssist"
    assert at.session_state["api_url"] == "http://127.0.0.1:8001"
    assert not [t for t in at.text_input if t.label == "API URL"]  # no SSRF knob


def test_code_compare_uses_constant_time_and_rejects_empty():
    from intakeassist.ui.demo import code_matches

    assert code_matches(CODE, CODE) and not code_matches("x", CODE)
    assert not code_matches("", "")  # an empty expected code never matches


def test_ui_limit_message_is_shown_politely(monkeypatch):
    from intakeassist.ui import client

    def limited(*a, **k):
        raise client.ApiError(429, LIMIT_MESSAGE)

    monkeypatch.setattr(client, "create_session", limited)
    at = AppTest.from_file(str(UI / "patient_chat.py"), default_timeout=30).run()
    at.button(key="start").click().run()
    assert at.info[0].value == LIMIT_MESSAGE and len(at.error) == 0


def test_ui_sends_the_same_owner_id_on_every_call(monkeypatch):
    from intakeassist.ui import client

    seen = []

    def create(base, pid, owner=None):
        seen.append(owner)
        return {"thread_id": "t-1"}

    def get(base, tid, owner=None):
        seen.append(owner)
        return {"status": "in_progress", "language": "en", "messages": [],
                "awaiting_review": False}  # fmt: skip

    monkeypatch.setattr(client, "create_session", create)
    monkeypatch.setattr(client, "get_session", get)
    at = AppTest.from_file(str(UI / "patient_chat.py"), default_timeout=30).run()
    at.button(key="start").click().run()
    assert len(set(seen)) == 1 and len(seen[0]) == 32
