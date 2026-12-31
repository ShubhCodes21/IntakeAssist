"""Mock API for UI work and screenshots (Task 12): the real FastAPI app and graph, but a
scripted fake LLM and an in-memory queue. No Anthropic call, no database write.

    uv run python scripts/ui_mock_api.py          # http://127.0.0.1:8001
    uv run streamlit run src/intakeassist/ui/app.py

The bot's LLM-written questions and the summary note are canned demo text (the fixed
emergency messages and probe questions are the real approved ones). Synthetic only.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import uvicorn
from langgraph.checkpoint.memory import InMemorySaver

from intakeassist import llm, store, tracing
from intakeassist.api import create_app
from intakeassist.db import make_serializer
from intakeassist.demo_examples import MockLLM
from intakeassist.graph import build_graph

QUEUE: dict[str, dict[str, Any]] = {}


def _upsert_queue(thread_id, patient_id, status, pinned=False, owner_id=None, priority_reason=None):
    now = datetime.now(UTC)
    row = QUEUE.setdefault(thread_id, {"thread_id": thread_id, "created_at": now,
                                       "owner_id": owner_id})  # fmt: skip
    row.update(patient_id=patient_id, status=status, updated_at=now,
               pinned=pinned or row.get("pinned", False))  # fmt: skip
    if priority_reason and not row.get("priority_reason"):
        row.update(priority_level="priority", priority_reason=priority_reason)


def _list_queue(limit=100, **kwargs):
    rows = sorted(QUEUE.values(), key=lambda r: (not r["pinned"],
                  not r.get("priority_reason"), r["created_at"]))  # fmt: skip
    return rows[:limit]


store.upsert_queue = _upsert_queue
store.list_queue = _list_queue
store.record_red_flags = lambda *a, **k: None
store.save_doctor_review = lambda *a, **k: None


def main() -> None:
    llm.set_llm(MockLLM())
    tracing.set_tracer(tracing.NoopTracer())  # never send traces, even if .env has keys

    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    uvicorn.run(create_app(memory_graph), host="127.0.0.1", port=8001)


if __name__ == "__main__":
    main()
