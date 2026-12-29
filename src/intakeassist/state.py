"""Graph state for the intake agent.

`IntakeState` is what flows between LangGraph nodes. Each node returns a partial
dict of the fields it changed; LangGraph merges it into the state. `messages`
uses the `add_messages` reducer, so nodes append messages instead of replacing
the list. Every other field is overwritten by the latest update.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, TypedDict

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
    Fields confirmed by the reviewing physician (21 Dec 2026). The 1-10 severity
    scale was dropped on her advice: patients tend to inflate it.
    """

    age: int | None = Field(None, ge=0, le=120, description="Age in years")
    chief_complaint: str | None = Field(None, description="Main problem, in the patient's words")
    onset: str | None = Field(None, description="When it started, e.g. '3 days ago'")
    duration: str | None = Field(None, description="How long it lasts / has lasted")
    location: str | None = Field(None, description="Body location of the problem")
    associated_symptoms: list[str] = Field(default_factory=list)
    conditions: list[str] = Field(
        default_factory=list, description="Known conditions, e.g. diabetes"
    )
    medications: list[str] = Field(
        default_factory=list, description="Current medicines (generic names after normalisation)"
    )
    allergies: list[str] = Field(default_factory=list)
    no_known_allergies: bool = Field(
        False, description="Patient explicitly said they have no allergies"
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

# Fields that must be filled before summarising (confirmed by the physician).
REQUIRED_FIELDS: tuple[str, ...] = (
    "age",
    "chief_complaint",
    "onset",
    "location",
    "medications",
    "allergies",
)


def required_fields(history: PatientHistory) -> tuple[str, ...]:
    """Required fields for this patient: the base list, plus vaccinations for elders."""
    if history.age is not None and history.age >= ELDERLY_AGE:
        return (*REQUIRED_FIELDS, "vaccinations")
    return REQUIRED_FIELDS


class RedFlagHit(BaseModel):
    """One rule that fired. Written to state and to the red_flag_audit table."""

    rule_id: str
    rule_name: str
    matched_phrase: str
    message_key: str  # key into rules.yaml `messages`, e.g. "emergency"
    turn: int
    partial: bool = False  # True = only some combo groups matched; ask the rule's probe_questions


class IntakeState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    language: Language
    patient_history: PatientHistory
    missing_fields: list[str]
    flags: list[RedFlagHit]
    turn_count: int
    status: Status

    # Filled in later in the flow
    draft_summary: str | None
    final_summary: str | None
    summary_diff: str | None
