"""Langfuse tracing: no-op without keys; with keys, the trace shape.

The Langfuse client here is real but exports to an in-memory OpenTelemetry exporter
and points at a closed local port, so nothing leaves the machine.
"""

from __future__ import annotations

import json
import uuid

import pytest
from fastapi.testclient import TestClient
from langfuse import Langfuse
from langgraph.checkpoint.memory import InMemorySaver
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode
from test_e2e import NORMAL_ASKS, NORMAL_EXTRACTS, NORMAL_PATIENT, ScriptedLLM

from intakeassist import llm, store, tracing
from intakeassist.api import create_app
from intakeassist.config import Settings
from intakeassist.db import make_serializer
from intakeassist.graph import NODE_NAMES, build_graph
from intakeassist.llm import CachedAnthropic, CacheMiss

TYPE = "langfuse.observation.type"


# --- choosing the tracer --------------------------------------------------------------


@pytest.mark.parametrize(("pk", "sk"), [("", ""), ("pk-lf-x", ""), ("", "sk-lf-x"), (" ", " ")])
def test_blank_keys_give_noop(pk, sk):
    settings = Settings(_env_file=None, langfuse_public_key=pk, langfuse_secret_key=sk)
    assert isinstance(tracing.make_tracer(settings), tracing.NoopTracer)


def test_keys_give_langfuse_tracer():
    seen = {}

    def factory(**kwargs):
        seen.update(kwargs)
        return object()

    settings = Settings(
        _env_file=None, langfuse_public_key=" pk-lf-x ", langfuse_secret_key="sk-lf-y",
        langfuse_host="https://us.cloud.langfuse.com",
    )  # fmt: skip
    tracer = tracing.make_tracer(settings, client_factory=factory)
    assert isinstance(tracer, tracing.LangfuseTracer)
    assert seen == {"public_key": "pk-lf-x", "secret_key": "sk-lf-y",
                    "base_url": "https://us.cloud.langfuse.com"}  # fmt: skip


def test_tests_use_the_noop_tracer():
    assert isinstance(tracing.get_tracer(), tracing.NoopTracer)


def test_noop_tracer_does_nothing():
    t = tracing.NoopTracer()
    with t.run("t", name="x") as r, t.span("s") as s, t.generation("g", model="m") as g:
        r.update(output=1), s.update(output=2), g.update(output=3)
    assert t.trace_id("t") is None


# --- a full conversation through the API, traced in memory ----------------------------


class _SDK:
    """Fake Anthropic SDK client that answers like ScriptedLLM, with usage."""

    def __init__(self, scripted: ScriptedLLM):
        self.scripted, self.messages, self.calls = scripted, self, 0

    def create(self, **request):
        self.calls += 1
        data = {**self.scripted.create(**request), "usage": {"input_tokens": 100,
                                                             "output_tokens": 10}}  # fmt: skip

        class _Msg:
            def model_dump(self, **kwargs):
                return data

        return _Msg()


@pytest.fixture
def exporter():
    exp = InMemorySpanExporter()
    client = Langfuse(
        public_key=f"pk-test-{uuid.uuid4()}", secret_key="sk-test",
        base_url="http://127.0.0.1:9", span_exporter=exp,
    )  # fmt: skip
    tracing.set_tracer(tracing.LangfuseTracer(client))
    yield exp, client
    client.shutdown()


@pytest.fixture
def writes(monkeypatch):
    for name in ("record_red_flags", "upsert_queue", "save_doctor_review"):
        monkeypatch.setattr(store, name, lambda *a, **k: None)


def _run_normal_intake(tmp_path, cache_only=False):
    scripted = ScriptedLLM(NORMAL_EXTRACTS, NORMAL_ASKS)
    sdk = _SDK(scripted)
    llm.set_llm(CachedAnthropic(client=sdk, cache_dir=tmp_path, cache_only=cache_only))

    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    with TestClient(create_app(memory_graph)) as c:
        tid = c.post("/sessions", json={"patient_id": "SYN-005"}).json()["thread_id"]
        for text in NORMAL_PATIENT:
            assert c.post(f"/sessions/{tid}/messages", json={"text": text}).status_code == 200
        assert c.post(f"/sessions/{tid}/review", json={}).status_code == 200
    return tid, sdk


def _spans(exp, client):
    client.flush()
    return exp.get_finished_spans()


def test_one_trace_per_session_with_turns_nodes_and_generations(tmp_path, writes, exporter):
    exp, client = exporter
    tid, sdk = _run_normal_intake(tmp_path)
    spans = _spans(exp, client)
    by_id = {s.context.span_id: s for s in spans}

    # one trace, keyed on the thread id; session and user ids on every span
    assert {format(s.context.trace_id, "032x") for s in spans} == {
        Langfuse.create_trace_id(seed=tid)
    }
    assert all(s.attributes["session.id"] == tid for s in spans)
    assert all(s.attributes["user.id"] == "SYN-005" for s in spans)

    # a root observation per graph run: 4 patient turns + 1 doctor review
    roots = [s for s in spans if s.attributes[TYPE] == "chain"]
    assert sorted(s.name for s in roots) == ["doctor-review"] + ["patient-turn"] * 4

    # a span per node, under its run
    nodes = [s for s in spans if s.attributes[TYPE] == "span" and s.name in NODE_NAMES]
    assert {s.name for s in nodes} == set(NODE_NAMES) - {"urgent_exit"}
    assert all(by_id[s.parent.span_id].attributes[TYPE] == "chain" for s in nodes)
    # the second-layer red-flag classifier: a span per patient turn, inside red_flag_check
    layer2 = [s for s in spans if s.name == "red_flag_classifier"]
    assert len(layer2) == 4
    assert {by_id[s.parent.span_id].name for s in layer2} == {"red_flag_check"}

    # a generation per LLM call, under the node that made it, with model and usage
    gens = [s for s in spans if s.attributes[TYPE] == "generation"]
    assert len(gens) == sdk.calls == 15  # 11 + one classifier call per patient turn
    assert {by_id[g.parent.span_id].name for g in gens} == {
        "extract",
        "red_flag_classifier",
        "ask_followup",
        "output_guard",
        "summarize",
    }
    sonnet = [g for g in gens if by_id[g.parent.span_id].name == "summarize"]
    assert sonnet[0].attributes["langfuse.observation.model.name"] == "claude-sonnet-5-5"
    usage = json.loads(gens[0].attributes["langfuse.observation.usage_details"])
    assert usage == {"input": 100, "output": 10}
    cost = json.loads(sonnet[0].attributes["langfuse.observation.cost_details"])
    assert cost == pytest.approx({"input": 100 * 2 / 1e6, "output": 10 * 10 / 1e6})

    # the interrupt is not an error: the doctor_review span says it is waiting
    reviews = [s for s in nodes if s.name == "doctor_review"]
    assert len(reviews) == 2  # paused, then resumed
    assert all(s.status.status_code != StatusCode.ERROR for s in spans)
    assert any("waiting" in s.attributes.get("langfuse.observation.output", "") for s in reviews)


def test_replay_from_cache_costs_nothing_and_never_calls_the_api(tmp_path, writes, exporter):
    exp, client = exporter
    _run_normal_intake(tmp_path)  # fills the cache
    exp.clear()
    _, sdk = _run_normal_intake(tmp_path, cache_only=True)
    assert sdk.calls == 0
    gens = [s for s in _spans(exp, client) if s.attributes[TYPE] == "generation"]
    assert len(gens) == 15
    for g in gens:
        assert json.loads(g.attributes["langfuse.observation.cost_details"]) == {
            "input": 0.0,
            "output": 0.0,
        }
        assert g.attributes["langfuse.observation.metadata.cached"] in (True, "true", "True")


def test_cache_only_miss_raises_without_calling_the_api(tmp_path):
    sdk = _SDK(ScriptedLLM([], []))
    client = CachedAnthropic(client=sdk, cache_dir=tmp_path, cache_only=True)
    with pytest.raises(CacheMiss):
        client.create(model="m", max_tokens=5, system="s", messages=[])
    assert sdk.calls == 0
