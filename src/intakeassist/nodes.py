"""Graph nodes (stubs).

Each node takes the current IntakeState and returns a dict containing only the
fields it changed. Bodies are TODO; the signatures, inputs/outputs and the
safety constraints in each docstring are the spec.

Flow (from the build plan):
    detect_language -> extract -> red_flag_check
        -> (hit)    urgent_exit -> END
        -> (no hit) route
              -> missing fields and turn_count < MAX_TURNS -> ask_followup -> output_guard
                 -> [interrupt: wait for patient] -> detect_language ...
              -> otherwise -> summarize -> doctor_review [interrupt] -> END
The edges and the `route` decision are written by hand in graph.py.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage

from intakeassist.language import classify_language
from intakeassist.state import IntakeState


def _latest_patient_text(state: IntakeState) -> str | None:
    for msg in reversed(state.get("messages", [])):
        if isinstance(msg, HumanMessage):
            return msg.text  # str content, or the text blocks joined
    return None


def detect_language(state: IntakeState) -> dict:
    """Classify the latest patient message as en / hi / hinglish. No LLM.

    Heuristic in language.py: Devanagari share > 30% -> hi; >= 2 romanised-Hindi
    words -> hinglish; else en, except that a very short message keeps the
    previous language. Writes: `language`.
    """
    text = _latest_patient_text(state)
    if text is None:
        return {}
    return {"language": classify_language(text, state.get("language"))}


def extract(state: IntakeState) -> dict:
    """Update PatientHistory from the conversation using Haiku structured output.

    Merge with the existing history; never drop fields already captured. Recompute
    `missing_fields` with state.required_fields(history) (adds vaccinations
    for age 50+). Increments `turn_count`.
    Writes: `patient_history`, `missing_fields`, `turn_count`.
    """
    # TODO
    return {}


def red_flag_check(state: IntakeState) -> dict:
    """Run rule_engine.match_rules over all patient text + extracted history.

    Pure Python, no LLM. On any hit: set `flags`, set status=URGENT, write each hit
    to red_flag_audit, and pin the case in intake_queue.
    Writes: `flags`, maybe `status`.
    """
    # TODO: call rule_engine.match_rules(...) once you've written it
    return {}


def urgent_exit(state: IntakeState) -> dict:
    """Send the FIXED message from rules.yaml `messages[<hit.message_key>][language]`.

    No LLM involved. If several rules fired, prefer `mental_health` alongside or over
    `emergency` per the doctor's answer. Writes: `messages` (AIMessage), `status`.
    """
    # TODO
    return {}


def ask_followup(state: IntakeState) -> dict:
    """Ask ONE question (Haiku) for the most important missing field, in the patient's language.

    Tools available to the model: normalize_medication (brand -> generic table) and
    get_past_visits (synthetic Postgres). Never diagnose, never suggest medicines or doses.
    Writes: `messages` (draft AIMessage, checked by output_guard before the patient sees it).
    """
    # TODO
    return {}


def output_guard(state: IntakeState) -> dict:
    """Block diagnosis or dosing advice in the outgoing message.

    Regex first (mg, "take X tablet", "you have <disease>", Hindi equivalents), then a
    Haiku yes/no classifier. If blocked, replace with a safe fallback question.
    After this, the graph interrupts to wait for the patient's reply.
    Writes: `messages` (possibly a replacement).
    """
    # TODO
    return {}


def summarize(state: IntakeState) -> dict:
    """Sonnet writes a structured English history + a 5-line readable note for the doctor.

    Only facts from PatientHistory/conversation; no diagnosis. Writes: `draft_summary`,
    `status`=AWAITING_DOCTOR.
    """
    # TODO
    return {}


def doctor_review(state: IntakeState) -> dict:
    """Human-in-the-loop: `interrupt()` with the draft; resume with the doctor's edited text.

    Store final text + diff in doctor_reviews. Writes: `final_summary`, `summary_diff`,
    `status`=COMPLETED.
    """
    # TODO: from langgraph.types import interrupt; edited = interrupt({...})
    return {}
