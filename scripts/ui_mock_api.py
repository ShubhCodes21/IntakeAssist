"""Mock API for UI work and screenshots (Task 12): the real FastAPI app and graph, but a
scripted fake LLM and an in-memory queue. No Anthropic call, no database write.

    uv run python scripts/ui_mock_api.py          # http://127.0.0.1:8001
    uv run streamlit run src/intakeassist/ui/app.py

The bot's LLM-written questions and the summary note are canned demo text (the fixed
emergency messages and probe questions are the real approved ones). Synthetic only.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from typing import Any

import uvicorn
from langgraph.checkpoint.memory import InMemorySaver

from intakeassist import llm, store, tracing
from intakeassist.api import create_app
from intakeassist.config import get_settings
from intakeassist.db import make_serializer
from intakeassist.graph import build_graph

QUEUE: dict[str, dict[str, Any]] = {}


def _upsert_queue(thread_id, patient_id, status, pinned=False):
    now = datetime.now(UTC)
    row = QUEUE.setdefault(thread_id, {"thread_id": thread_id, "created_at": now})
    row.update(patient_id=patient_id, status=status, updated_at=now,
               pinned=pinned or row.get("pinned", False))  # fmt: skip


def _list_queue(limit=100):
    rows = sorted(QUEUE.values(), key=lambda r: (not r["pinned"], r["created_at"]))
    return rows[:limit]


store.upsert_queue = _upsert_queue
store.list_queue = _list_queue
store.record_red_flags = lambda *a, **k: None
store.save_doctor_review = lambda *a, **k: None


def _text(response: str) -> dict:
    return {"content": [{"type": "text", "text": response}], "stop_reason": "end_turn",
            "usage": {"input_tokens": 0, "output_tokens": 0}}  # fmt: skip


def _tool(name: str, data: dict) -> dict:
    block = {"type": "tool_use", "id": "toolu_mock", "name": name, "input": data}
    usage = {"input_tokens": 0, "output_tokens": 0}
    return {"content": [block], "stop_reason": "tool_use", "usage": usage}


def _extract(transcript: str) -> dict:
    """Very small keyword extractor for the demo chats."""
    said = " ".join(line[9:] for line in transcript.splitlines() if line.startswith("Patient: "))
    low = said.casefold()
    out: dict[str, Any] = {}
    first = next((line[9:] for line in transcript.splitlines() if line.startswith("Patient: ")), "")
    if first:
        out["chief_complaint"] = first
    if "2 din" in low or "two days" in low:
        out["onset"] = "2 days ago"
    if "two weeks" in low:
        out["onset"] = "2 weeks ago"
    if age := re.search(r"\b(\d{1,3})\s*(?:saal|years|y\b)", low):
        out["age"] = int(age.group(1))
    elif "i'm 70" in low:
        out["age"] = 70
    if "no illnesses" in low or "koi bimari nahi" in low:
        out.update(conditions=[], medications=[], allergies=[])
    if "bp" in low and "telma" in low:
        out.update(conditions=["high BP"], medications=["Telma"], allergies=[])
    if "flu" in low:
        out["vaccinations"] = ["flu (2025)"]
    if "constant" in low or "comes and goes" in low:
        out.update(duration="worse on stairs, eases with rest", location="right knee",
                   associated_symptoms=[])  # fmt: skip
    return out


ASKS = {
    "en": {
        "age": "How old are you?",
        "conditions": "Do you have any long-term illnesses, take any medicines regularly, "
        "or have any allergies?",
        "vaccinations": "Which vaccines have you taken as an adult?",
        "wrapup": "Is the pain constant or does it come and go, and is there anything else "
        "the doctor should know?",
    },
    "hinglish": {
        "age": "Sun ke bura laga. Aapki umar kitni hai?",
        "conditions": "Kya aapko koi purani bimari hai, aap roz koi dawai lete hain, aur kisi "
        "cheez se allergy hai?",
        "vaccinations": "Aapne bade hone ke baad kaun se vaccine lagwaye hain?",
        "wrapup": "Bukhar lagatar rehta hai ya aata-jaata hai, aur kya doctor ko kuch aur "
        "batana hai?",
    },
}

NOTE = (
    "70-year-old with right knee pain for two weeks, worse on stairs.\n"
    "Pain eases with rest; no other symptoms reported.\n"
    "Known high BP, takes Telma (telmisartan).\n"
    "No known allergies. Flu vaccine in 2025.\n"
    "No red flags during the intake."
)


class MockLLM:
    def create(self, **kw: Any) -> dict:
        system, tools = kw.get("system", ""), kw.get("tools") or []
        user = kw["messages"][0]["content"] if kw.get("messages") else ""
        user = user if isinstance(user, str) else ""
        if tools and tools[0]["name"] == "record_patient_history":
            return _tool("record_patient_history", _extract(user))
        if tools and tools[0]["name"] == "report_red_flags":
            return _tool("report_red_flags", {"suspected": []})
        if system.startswith("You check one message"):
            return _text("NO")
        if kw["model"] == get_settings().sonnet_model:
            return _text(NOTE)
        lang = "hinglish" if "Hinglish" in system else "en"
        topics = user.split("<ask_about>")[-1]
        if "anything else they want" in topics:
            key = "wrapup"
        elif "their age" in topics:
            key = "age"
        elif "long-term illnesses" in topics:
            key = "conditions"
        elif "vaccines" in topics:
            key = "vaccinations"
        else:
            key = "wrapup"
        return _text(ASKS[lang][key])


def main() -> None:
    llm.set_llm(MockLLM())
    tracing.set_tracer(tracing.NoopTracer())  # never send traces, even if .env has keys

    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    uvicorn.run(create_app(memory_graph), host="127.0.0.1", port=8001)


if __name__ == "__main__":
    main()
