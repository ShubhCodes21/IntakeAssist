"""Scripted stand-in for the LLM, and the seeded synthetic example cases (Task 13).

MockLLM answers extract, the red-flag classifier, ask_followup, the output guard and
the summary with canned demo text, so the real graph runs with no Anthropic call. It is
used to seed the example cases every public-demo visitor sees (read-only), and by
scripts/ui_mock_api.py for UI work. The fixed emergency messages and probe questions in
these chats are the real approved texts; the other bot lines are canned. Synthetic only.

    python -m intakeassist.demo_examples          # seed the examples (skips if present)
    python -m intakeassist.demo_examples --reset  # delete and re-seed them
"""

from __future__ import annotations

import argparse
import re
import uuid
from typing import Any

from langchain_core.messages import HumanMessage

from intakeassist import llm, store, tracing
from intakeassist.config import get_settings
from intakeassist.state import Status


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
    if "constant" in low or "comes and goes" in low or "lagatar" in low:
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

NOTES = {
    "knee": (
        "70-year-old with right knee pain for two weeks, worse on stairs.\n"
        "Pain eases with rest; no other symptoms reported.\n"
        "Known high BP, takes Telma (telmisartan).\n"
        "No known allergies. Flu vaccine in 2025.\n"
        "No red flags during the intake."
    ),
    "bukhar": (
        "34-year-old with fever and body ache for 2 days.\n"
        "Fever is constant.\n"
        "No long-term illnesses and no regular medicines.\n"
        "No known allergies.\n"
        "No red flags during the intake."
    ),
}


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
            transcript = user.casefold()
            return _text(next((n for k, n in NOTES.items() if k in transcript), NOTES["knee"]))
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


# (patient id, patient messages): what each example case contains.
EXAMPLES: list[tuple[str | None, list[str]]] = [
    ("SYN-019", [
        "I'm 70 and my right knee has been hurting for two weeks, it gets worse on the stairs.",
        "I have high BP and take Telma, no allergies.",
        "I had the flu vaccine in 2025.",
        "It comes and goes, worse on stairs, nothing else.",
    ]),
    ("SYN-017", ["papa ka muh tedha ho gaya hai aur theek se bol nahi pa rahe"]),
    ("SYN-005", [
        "Mujhe 2 din se bukhar hai aur badan dard ho raha hai",
        "34 saal, koi bimari nahi, koi dawai nahi, allergy nahi",
        "Bukhar lagatar hai, aur kuch nahi",
    ]),
    ("SYN-012", ["Kal se seene me halka dard hai", "nahi", "nahi"]),
]  # fmt: skip


def run_example(graph: Any, patient_id: str | None, messages: list[str], owner: str) -> str:
    """Start a chat the way POST /sessions does, then send the patient messages."""
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    graph.update_state(
        config,
        {"patient_id": patient_id, "status": Status.IN_PROGRESS, "turn_count": 0},
        as_node="output_guard",
    )
    store.upsert_queue(thread_id, patient_id, Status.IN_PROGRESS.value, owner_id=owner)
    for text in messages:
        graph.invoke({"messages": [HumanMessage(text)]}, config)
    return thread_id


def existing_examples() -> list[str]:
    rows = store.list_queue(500, only_owner=True, owner_id=None)
    return [r["thread_id"] for r in rows if r["owner_id"] == store.EXAMPLE_OWNER]


def main() -> None:
    from intakeassist.db import close_pool, init_checkpointer, run_init_sql
    from intakeassist.graph import build_graph

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reset", action="store_true", help="delete the examples and re-seed")
    args = ap.parse_args()

    llm.set_llm(MockLLM())  # never the real API
    tracing.set_tracer(tracing.NoopTracer())
    run_init_sql()
    saver = init_checkpointer()
    graph = build_graph().compile(checkpointer=saver)
    try:
        old = existing_examples()
        if old and not args.reset:
            print(f"{len(old)} example cases already present; nothing to do (--reset to redo)")
            return
        for thread_id in old:
            saver.delete_thread(thread_id)
        store.delete_demo_rows(old)
        for patient_id, messages in EXAMPLES:
            thread_id = run_example(graph, patient_id, messages, store.EXAMPLE_OWNER)
            print("seeded example", thread_id, patient_id)
    finally:
        close_pool()


if __name__ == "__main__":
    main()
