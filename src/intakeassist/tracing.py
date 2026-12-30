"""Langfuse tracing (SDK v5, OpenTelemetry based). A no-op when the keys are blank.

Shape in Langfuse:
- one TRACE per intake session: trace id = Langfuse.create_trace_id(seed=thread_id),
  session id = thread_id, user id = the synthetic patient id;
- one root observation per graph run ("patient-turn" / "doctor-review", from api.py);
- one SPAN per node (nodes.py, @traced_node);
- one GENERATION per LLM call (llm.CachedAnthropic), with model, input, output,
  token usage and cost. A response served from .cache/llm is marked cached=True
  and costs 0.

Tracing must never break a chat: the SDK exports in the background, and the
helpers here only wrap the work. Tests use NoopTracer (conftest) unless a test
installs a tracer with an in-memory exporter.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from intakeassist.config import Settings, get_settings

TRACE_NAME = "intake-session"


class _NoopObservation:
    def update(self, **kwargs: Any) -> None:
        pass


_NOOP = _NoopObservation()


class NoopTracer:
    enabled = False

    @contextmanager
    def run(self, thread_id: str, *, name: str, patient_id: str | None = None,
            input: Any = None) -> Iterator[Any]:  # fmt: skip
        yield _NOOP

    @contextmanager
    def span(self, name: str, *, input: Any = None) -> Iterator[Any]:
        yield _NOOP

    @contextmanager
    def generation(self, name: str, *, model: str, input: Any = None,
                   model_parameters: dict[str, Any] | None = None) -> Iterator[Any]:  # fmt: skip
        yield _NOOP

    def trace_id(self, thread_id: str) -> str | None:
        return None

    def flush(self) -> None:
        pass

    def shutdown(self) -> None:
        pass


class LangfuseTracer:
    enabled = True

    def __init__(self, client: Any) -> None:
        self.client = client

    def trace_id(self, thread_id: str) -> str:
        from langfuse import Langfuse

        return Langfuse.create_trace_id(seed=thread_id)

    @contextmanager
    def run(self, thread_id: str, *, name: str, patient_id: str | None = None,
            input: Any = None) -> Iterator[Any]:  # fmt: skip
        from langfuse import propagate_attributes

        with (
            propagate_attributes(session_id=thread_id, user_id=patient_id, trace_name=TRACE_NAME),
            self.client.start_as_current_observation(
                trace_context={"trace_id": self.trace_id(thread_id)},
                name=name,
                as_type="chain",
                input=input,
            ) as obs,
        ):
            yield obs

    @contextmanager
    def span(self, name: str, *, input: Any = None) -> Iterator[Any]:
        with self.client.start_as_current_observation(
            name=name, as_type="span", input=input
        ) as obs:
            yield obs

    @contextmanager
    def generation(self, name: str, *, model: str, input: Any = None,
                   model_parameters: dict[str, Any] | None = None) -> Iterator[Any]:  # fmt: skip
        with self.client.start_as_current_observation(
            name=name, as_type="generation", model=model, input=input,
            model_parameters=model_parameters,
        ) as obs:  # fmt: skip
            yield obs

    def flush(self) -> None:
        self.client.flush()

    def shutdown(self) -> None:
        self.client.shutdown()


Tracer = NoopTracer | LangfuseTracer


def make_tracer(settings: Settings, client_factory: Any = None) -> Tracer:
    """LangfuseTracer if both keys are set, else NoopTracer."""
    if not (settings.langfuse_public_key.strip() and settings.langfuse_secret_key.strip()):
        return NoopTracer()
    if client_factory is None:
        from langfuse import Langfuse

        client_factory = Langfuse
    return LangfuseTracer(
        client_factory(
            public_key=settings.langfuse_public_key.strip(),
            secret_key=settings.langfuse_secret_key.strip(),
            base_url=settings.langfuse_host.strip(),
        )
    )


_tracer: Tracer | None = None


def get_tracer() -> Tracer:
    global _tracer
    if _tracer is None:
        _tracer = make_tracer(get_settings())
    return _tracer


def set_tracer(tracer: Tracer | None) -> None:
    """Replace the tracer (tests). None = rebuild from settings on next use."""
    global _tracer
    _tracer = tracer
