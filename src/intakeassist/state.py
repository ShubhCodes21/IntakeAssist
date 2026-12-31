"""Graph state for the intake agent.

`IntakeState` is what flows between LangGraph nodes. Each node returns a partial
dict of the fields it changed; LangGraph merges it into the state. `messages`
uses the `add_messages` reducer, so nodes append messages instead of replacing
the list. Every other field is overwritten by the latest update.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field


class Language(StrEnum):
    EN = "en"
    HI = "hi"  # Devanagari Hindi
    HINGLISH = "hinglish"  # romanised Hindi / code-mixed


class Status(StrEnum):
    IN_PROGRESS = "in_progress"  # still collecting history
    URGENT = "urgent"  # a red flag fired; conversation ended with the fixed message
    AWAITING_DOCTOR = "awaiting_doctor"  # summary written, waiting at doctor_review
    COMPLETED = "completed"  # doctor approved/edited the summary


class PatientHistory(BaseModel):
    """Structured history filled in by `extract` (Haiku structured output).

    Every field is optional because it is filled in gradually over the conversation.
    For list fields: None = not asked yet; [] = patient explicitly said none.
    Fields confirmed by the reviewing physician (21 Dec 2026). The 1-10 severity
    scale was dropped on her advice: patients tend to inflate it.
    """

    age: int | None = Field(None, ge=0, le=120, description="Age in years")
    chief_complaint: str | None = Field(None, description="Main problem, in the patient's words")
    onset: str | None = Field(None, description="When it started, e.g. '3 days ago'")
    duration: str | None = Field(None, description="How long it lasts / has lasted")
    location: str | None = Field(None, description="Body location of the problem")
    associated_symptoms: list[str] | None = Field(
        None, description="Other symptoms. None = not asked yet; [] = patient says none"
    )
    conditions: list[str] | None = Field(
        None, description="Known conditions, e.g. diabetes. None = not asked yet; [] = none"
    )
    medications: list[str] | None = Field(
        None,
        description="Current medicines (generic names after normalisation). "
        "None = not asked yet; [] = none",
    )
    allergies: list[str] | None = Field(
        None, description="None = not asked yet; [] = no known allergies"
    )
    vaccinations: list[str] | None = Field(
        None,
        description=(
            "Vaccines taken (asked only for patients aged ELDERLY_AGE+). "
            "None = not asked yet; [] = patient says none."
        ),
    )


# Physician review (22 Dec 2026): elderly patients have lower immunity, so ask
# whether and which vaccines they have taken. She said ">50-55"; 50 is used.
ELDERLY_AGE = 50

# Two levels (decided by Shubh, 29 Dec 2026, from the physician's field list):
# REQUIRED fields block summarize; OPTIONAL fields are collected if mentioned and
# asked only if turns remain. summarize marks uncollected optional fields "not asked".
REQUIRED_FIELDS: tuple[str, ...] = (
    "age",
    "chief_complaint",
    "onset",
    "conditions",
    "medications",
    "allergies",
)
OPTIONAL_FIELDS: tuple[str, ...] = (
    "duration",
    "location",
    "associated_symptoms",
)


def required_fields(history: PatientHistory) -> tuple[str, ...]:
    """Required fields for this patient: the base list, plus vaccinations for elders."""
    if history.age is not None and history.age >= ELDERLY_AGE:
        return (*REQUIRED_FIELDS, "vaccinations")
    return REQUIRED_FIELDS


def _is_filled(value: object) -> bool:
    """None and blank strings are missing. 0 (age) and [] (explicit none) are filled."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


def missing_fields(history: PatientHistory) -> list[str]:
    """Required fields (incl. vaccinations for 50+) not yet filled. Blocks summarize."""
    return [f for f in required_fields(history) if not _is_filled(getattr(history, f))]


def optional_missing(history: PatientHistory) -> list[str]:
    """Optional fields not yet filled. Ask only if turns remain."""
    return [f for f in OPTIONAL_FIELDS if not _is_filled(getattr(history, f))]


class RedFlagHit(BaseModel):
    """One rule that fired. Written to state and to the red_flag_audit table."""

    rule_id: str
    rule_name: str
    matched_phrase: str
    message_key: str  # key into rules.yaml `messages`, e.g. "emergency"
    turn: int
    partial: bool = False  # True = only some combo groups matched; ask the rule's probe_questions
    # Which layer found it: match_rules ("rules") or the Haiku second layer ("classifier").
    source: Literal["rules", "classifier"] = "rules"


class IntakeState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    patient_id: str | None  # synthetic id (SYN-...), set at session start; may be unknown
    language: Language
    patient_history: PatientHistory
    missing_fields: list[str]
    flags: list[RedFlagHit]
    asked_probes: list[str]  # "<rule_id>:<index>" of probe questions already sent
    # Task 15 (physician, answer b): an unclear answer to a probe question gets the same
    # question once more. probe_repeat = the key to repeat now (set each turn by
    # red_flag_check); reasked_probes = keys already repeated (never twice).
    probe_repeat: str | None
    reasked_probes: list[str]
    wrapup_asked: bool  # the one final question (optional fields + anything else) was sent
    last_topics: list[str]  # fields the last LLM-written question asked about (not twice in a row)
    turn_count: int
    status: Status

    # Filled in later in the flow
    draft_summary: str | None
    final_summary: str | None
    summary_diff: str | None
