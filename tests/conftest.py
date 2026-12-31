"""Shared test fixtures. No test may reach the real Anthropic API."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from intakeassist import llm, tracing


class _NoRealLLM:
    def create(self, **kwargs: Any) -> dict[str, Any]:
        raise AssertionError("a test tried to call the real LLM; use the fake_llm fixture")


@pytest.fixture(autouse=True)
def _no_real_tracing():
    """Never send traces to Langfuse from tests, even when .env has keys."""
    tracing.set_tracer(tracing.NoopTracer())
    yield
    tracing.set_tracer(tracing.NoopTracer())


@pytest.fixture(autouse=True)
def _block_real_llm():
    llm.set_llm(_NoRealLLM())
    yield
    llm.set_llm(None)


def text_response(text: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": text}], "stop_reason": "end_turn"}


def tool_response(name: str, tool_input: dict[str, Any], tool_id: str = "toolu_1") -> dict:
    return {
        "content": [{"type": "tool_use", "id": tool_id, "name": name, "input": tool_input}],
        "stop_reason": "tool_use",
    }


RED_FLAG_TOOL = "report_red_flags"


class FakeLLM:
    """Returns queued responses (or the result of a function) and records every call.

    The second-layer red-flag classifier (Task 10c) is answered separately, so tests
    written before it keep their call queues and counts: its calls go to
    `classifier_calls`, and it answers "nothing suspected" unless a test queued answers
    with `suspect(...)` (each answer: a list of (rule_id, quote), or an Exception to
    raise).
    """

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []
        self.classifier_calls: list[dict[str, Any]] = []
        self._suspected: list[Any] = []
        self._queue: list[dict[str, Any]] = []
        self._fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None

    def suspect(self, *answers: Any) -> FakeLLM:
        self._suspected.extend(answers)
        return self

    def queue(self, *responses: dict[str, Any]) -> FakeLLM:
        self._queue.extend(responses)
        return self

    def respond_with(self, fn: Callable[[dict[str, Any]], dict[str, Any]]) -> FakeLLM:
        self._fn = fn
        return self

    def create(self, **kwargs: Any) -> dict[str, Any]:
        assert "temperature" not in kwargs
        tools = kwargs.get("tools") or []
        if tools and tools[0]["name"] == RED_FLAG_TOOL:
            self.classifier_calls.append(kwargs)
            answer = self._suspected.pop(0) if self._suspected else []
            if isinstance(answer, Exception):
                raise answer
            suspected = [{"rule_id": r, "quote": q} for r, q in answer]
            return tool_response(RED_FLAG_TOOL, {"suspected": suspected})
        self.calls.append(kwargs)
        if self._fn is not None:
            return self._fn(kwargs)
        assert self._queue, "FakeLLM: no response queued"
        return self._queue.pop(0)


@pytest.fixture
def fake_llm() -> FakeLLM:
    fake = FakeLLM()
    llm.set_llm(fake)
    return fake
