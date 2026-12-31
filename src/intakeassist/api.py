"""FastAPI app: patient chat sessions, the doctor's queue and review.

Run:  uv run uvicorn intakeassist.api:app --port 8001
(8001 because ClauseLens uses 8000.)

Endpoints
  POST /sessions                  start an intake -> thread_id
  POST /sessions/{id}/messages    one patient message -> the bot's reply
  GET  /sessions/{id}             the session's state (transcript, history, flags, summary)
  GET  /queue                     intake queue, urgent (pinned) first
  POST /sessions/{id}/review      doctor's final summary -> resumes doctor_review
  GET  /health

One patient message = one graph run; the Postgres checkpointer keeps the state.
Synthetic patients only: a patient id, when given, must look like SYN-001.

Public demo (DEMO_MODE, Task 13): the API listens on 127.0.0.1 only, behind the
Streamlit UI. Each browser session sends its random owner id in X-Owner-Id; a visitor
sees the seeded examples (read-only) plus their own chats. New chats and messages get
429 with LIMIT_MESSAGE, and no LLM call, once today's spend or session count reaches
the limit. Demo chats older than 24 h are deleted at startup and once an hour.
"""

from __future__ import annotations

import logging
import re
import threading
import uuid
from collections.abc import Callable, Iterator
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Command
from pydantic import BaseModel, Field

from intakeassist import store
from intakeassist.config import check_demo_settings, get_settings
from intakeassist.state import PatientHistory, RedFlagHit, Status
from intakeassist.tracing import get_tracer

MAX_MESSAGE_CHARS = 2000
OWNER_PATTERN = r"^[A-Za-z0-9-]{8,64}$"
LIMIT_MESSAGE = "Demo limit reached for today. Please try again tomorrow."
CLEANUP_EVERY_SECONDS = 3600
log = logging.getLogger(__name__)
CLOSED = {Status.URGENT.value, Status.AWAITING_DOCTOR.value, Status.COMPLETED.value}

# --- request / response models ----------------------------------------------------------


class NewSession(BaseModel):
    patient_id: str | None = Field(None, pattern=r"^SYN-\d{3}$")


class SessionCreated(BaseModel):
    thread_id: str
    patient_id: str | None
    status: str


class PatientMessage(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


class ChatTurn(BaseModel):
    role: str  # "patient" | "assistant"
    text: str


class Reply(BaseModel):
    thread_id: str
    reply: str | None  # the bot message of this turn (None only if there was none)
    status: str
    language: str | None
    turn_count: int
    awaiting_review: bool


class SessionView(BaseModel):
    thread_id: str
    patient_id: str | None
    status: str
    language: str | None
    turn_count: int
    messages: list[ChatTurn]
    patient_history: PatientHistory
    missing_fields: list[str]
    flags: list[RedFlagHit]
    asked_probes: list[str] = []  # "<rule_id>:<index>" of probe questions already sent
    priority_reason: str | None = None  # doctor-queue priority (Task 15b)
    draft_summary: str | None
    final_summary: str | None
    summary_diff: str | None
    awaiting_review: bool


class QueueItem(BaseModel):
    thread_id: str
    patient_id: str | None
    status: str
    pinned: bool
    is_example: bool = False  # a seeded synthetic example (read-only in demo mode)
    priority_level: str | None = None  # "priority" (Task 15b); urgent cases are pinned
    priority_reason: str | None = None  # e.g. "Headache with known high BP"
    created_at: datetime
    updated_at: datetime


class Review(BaseModel):
    final_summary: str = Field("", max_length=20000)  # empty = approve the draft as is


class ReviewResult(BaseModel):
    thread_id: str
    status: str
    final_summary: str
    summary_diff: str


# --- app ---------------------------------------------------------------------------------


def _default_graph() -> Iterator[Any]:
    """Compile the graph on the Postgres checkpointer for the app's lifetime."""
    from intakeassist.db import close_pool, get_checkpointer, init_checkpointer, run_init_sql
    from intakeassist.graph import build_graph

    run_init_sql()  # app tables, idempotent (a fresh Neon database gets them here)
    init_checkpointer()
    try:
        yield build_graph().compile(checkpointer=get_checkpointer())
    finally:
        close_pool()


def cleanup_old_demo_chats(graph: Any) -> int:
    """Delete visitor chats older than DEMO_CHAT_MAX_AGE_HOURS (rows and checkpoints).
    The seeded examples and chats made outside demo mode are never touched."""
    threads = store.old_demo_threads(get_settings().demo_chat_max_age_hours)
    for thread_id in threads:
        graph.checkpointer.delete_thread(thread_id)
    store.delete_demo_rows(threads)
    if threads:
        log.info("deleted %d demo chats older than the limit", len(threads))
    return len(threads)


def _cleanup_loop(graph: Any, stop: threading.Event) -> None:
    while not stop.wait(CLEANUP_EVERY_SECONDS):
        try:
            cleanup_old_demo_chats(graph)
        except Exception:  # keep serving; try again next hour
            log.exception("demo cleanup failed")


def create_app(graph_factory: Callable[[], Iterator[Any]] = _default_graph) -> FastAPI:
    """`graph_factory` yields a compiled graph (tests pass one with an in-memory saver)."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        check_demo_settings()  # demo mode without an access code: refuse to start
        factory = graph_factory()
        app.state.graph = next(factory)
        stop = threading.Event()
        if get_settings().demo_mode:
            cleanup_old_demo_chats(app.state.graph)
            threading.Thread(
                target=_cleanup_loop, args=(app.state.graph, stop), daemon=True
            ).start()
        try:
            yield
        finally:
            stop.set()
            get_tracer().shutdown()  # sends any buffered traces
            next(factory, None)

    app = FastAPI(title="IntakeAssist", version="0.1.0", lifespan=lifespan)

    def graph(request: Request):
        return request.app.state.graph

    def config(thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}}

    def snapshot(request: Request, thread_id: str):
        snap = graph(request).get_state(config(thread_id))
        if not snap.values:
            raise HTTPException(404, "session not found")
        return snap

    def awaiting_review(snap) -> bool:
        return "doctor_review" in snap.next

    def demo() -> bool:
        return get_settings().demo_mode

    def visitor(owner: str | None) -> str | None:
        """The visitor's owner id (demo mode). Malformed -> 400."""
        if owner is None:
            return None
        if not re.fullmatch(OWNER_PATTERN, owner):
            raise HTTPException(400, "bad owner id")
        return owner

    def check_access(thread_id: str, owner: str | None, *, write: bool) -> None:
        """Demo mode: a visitor reaches only their own chats; examples are read-only.
        Someone else's chat looks the same as a missing one (404)."""
        if not demo():
            return
        found, row_owner = store.queue_owner(thread_id)
        if found and row_owner == store.EXAMPLE_OWNER:
            if write:
                raise HTTPException(403, "example cases are read-only")
            return
        if not found or owner is None or row_owner != owner:
            raise HTTPException(404, "session not found")

    def check_limits(*, new_chat: bool) -> None:
        """Demo mode: stop before any LLM call once today's limit is reached."""
        if not demo():
            return
        settings = get_settings()
        over = store.spend_today() >= settings.daily_budget_usd
        if new_chat:
            over = over or store.sessions_today() >= settings.max_sessions_per_day
        if over:
            raise HTTPException(429, LIMIT_MESSAGE)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/sessions", status_code=201)
    def create_session(
        request: Request,
        body: NewSession | None = None,
        x_owner_id: str | None = Header(None),
    ) -> SessionCreated:
        body = body or NewSession()
        owner = visitor(x_owner_id)
        if demo() and owner is None:
            raise HTTPException(400, "owner id required")
        check_limits(new_chat=True)
        thread_id = str(uuid.uuid4())
        # Seed the thread as if the bot had just spoken, so the first patient message
        # starts a normal run from START.
        graph(request).update_state(
            config(thread_id),
            {"patient_id": body.patient_id, "status": Status.IN_PROGRESS, "turn_count": 0},
            as_node="output_guard",
        )
        store.upsert_queue(thread_id, body.patient_id, Status.IN_PROGRESS.value, owner_id=owner)
        return SessionCreated(
            thread_id=thread_id, patient_id=body.patient_id, status=Status.IN_PROGRESS.value
        )

    @app.post("/sessions/{thread_id}/messages")
    def post_message(
        request: Request,
        thread_id: str,
        body: PatientMessage,
        x_owner_id: str | None = Header(None),
    ) -> Reply:
        check_access(thread_id, visitor(x_owner_id), write=True)
        snap = snapshot(request, thread_id)
        status = str(snap.values.get("status", Status.IN_PROGRESS))
        if status in CLOSED or snap.next:
            raise HTTPException(409, f"session is not taking messages (status: {status})")
        text = body.text.strip()
        if not text:
            raise HTTPException(422, "empty message")
        check_limits(new_chat=False)

        before = len(snap.values.get("messages", []))
        patient_id = snap.values.get("patient_id")
        with get_tracer().run(
            thread_id, name="patient-turn", patient_id=patient_id, input={"text": text}
        ) as run:
            result = graph(request).invoke({"messages": [HumanMessage(text)]}, config(thread_id))
            new = result.get("messages", [])[before + 1 :]
            reply = next((m.text for m in reversed(new) if isinstance(m, AIMessage)), None)
            run.update(output={"reply": reply, "status": str(result.get("status", ""))})
        return Reply(
            thread_id=thread_id,
            reply=reply,
            status=str(result.get("status", Status.IN_PROGRESS)),
            language=result.get("language"),
            turn_count=result.get("turn_count", 0),
            awaiting_review=bool(result.get("__interrupt__")),
        )

    @app.get("/sessions/{thread_id}")
    def get_session(
        request: Request, thread_id: str, x_owner_id: str | None = Header(None)
    ) -> SessionView:
        check_access(thread_id, visitor(x_owner_id), write=False)
        snap = snapshot(request, thread_id)
        v = snap.values
        turns = [
            ChatTurn(role="patient" if isinstance(m, HumanMessage) else "assistant", text=m.text)
            for m in v.get("messages", [])
            if isinstance(m, HumanMessage | AIMessage)
        ]
        return SessionView(
            thread_id=thread_id,
            patient_id=v.get("patient_id"),
            status=str(v.get("status", Status.IN_PROGRESS)),
            language=v.get("language"),
            turn_count=v.get("turn_count", 0),
            messages=turns,
            patient_history=v.get("patient_history") or PatientHistory(),
            missing_fields=v.get("missing_fields", []),
            flags=v.get("flags", []),
            asked_probes=v.get("asked_probes", []),
            priority_reason=v.get("priority_reason"),
            draft_summary=v.get("draft_summary"),
            final_summary=v.get("final_summary"),
            summary_diff=v.get("summary_diff"),
            awaiting_review=awaiting_review(snap),
        )

    @app.get("/queue")
    def get_queue(limit: int = 100, x_owner_id: str | None = Header(None)) -> list[QueueItem]:
        rows = store.list_queue(limit, only_owner=demo(), owner_id=visitor(x_owner_id))
        return [
            QueueItem(**row, is_example=row.get("owner_id") == store.EXAMPLE_OWNER) for row in rows
        ]

    @app.post("/sessions/{thread_id}/review")
    def post_review(
        request: Request, thread_id: str, body: Review, x_owner_id: str | None = Header(None)
    ) -> ReviewResult:
        check_access(thread_id, visitor(x_owner_id), write=True)
        snap = snapshot(request, thread_id)
        if not awaiting_review(snap):
            raise HTTPException(409, "session is not waiting for a doctor review")
        with get_tracer().run(
            thread_id, name="doctor-review", patient_id=snap.values.get("patient_id"),
            input={"edited": bool(body.final_summary.strip())},
        ) as run:  # fmt: skip
            result = graph(request).invoke(
                Command(resume={"final_summary": body.final_summary}), config(thread_id)
            )
            run.update(output={"status": str(result["status"])})
        return ReviewResult(
            thread_id=thread_id,
            status=str(result["status"]),
            final_summary=result["final_summary"],
            summary_diff=result["summary_diff"],
        )

    return app


app = create_app()
