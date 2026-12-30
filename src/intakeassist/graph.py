"""Builds the LangGraph StateGraph: nodes, edges and route_after_red_flags().

The edges and the routing were written by hand (Shubh). One patient message is one
graph run (START ... output_guard or urgent_exit -> END); the checkpointer keeps the
state between runs. summarize -> doctor_review pauses with interrupt() until the
doctor's text resumes it. Routing contract: tests/test_graph_routing.py.
"""

from langgraph.graph import END, START, StateGraph

from intakeassist import nodes
from intakeassist.config import get_settings
from intakeassist.state import IntakeState, PatientHistory, missing_fields

NODE_NAMES = (
    "detect_language",
    "extract",
    "red_flag_check",
    "urgent_exit",
    "ask_followup",
    "output_guard",
    "summarize",
    "doctor_review",
)


def route_after_red_flags(state: IntakeState) -> str:
    """Where to go after the red-flag check. Order matters: safety first."""
    # 1. A full red-flag hit ends the chat with the fixed emergency message.
    if any(not hit.partial for hit in state.get("flags", [])):
        return "urgent_exit"
    # 2. Unasked safety probe questions go next, even at the turn limit.
    if nodes.next_probe(state) is not None:
        return "ask_followup"
    turns_left = state.get("turn_count", 0) < get_settings().max_turns
    history = state.get("patient_history") or PatientHistory()
    # 3. Required fields still missing.
    if missing_fields(history) and turns_left:
        return "ask_followup"
    # 4. One wrap-up question (optional fields + "anything else"), asked once.
    if not state.get("wrapup_asked") and turns_left:
        return "ask_followup"
    # 5. Done (or out of turns): write the summary for the doctor.
    return "summarize"


def build_graph() -> StateGraph:
    """Return the (uncompiled) graph with all nodes registered.

    Compile later with a checkpointer, e.g.:
        from langgraph.checkpoint.postgres import PostgresSaver
        with PostgresSaver.from_conn_string(settings.database_url) as cp:
            cp.setup()
            app = build_graph().compile(checkpointer=cp)
    """
    g = StateGraph(IntakeState)
    for name in NODE_NAMES:
        g.add_node(name, getattr(nodes, name))
    # One patient message = one run: START ... output_guard -> END.
    # The checkpointer keeps state between runs; the next message starts a new run.
    g.add_edge(START, "detect_language")
    g.add_edge("detect_language", "extract")
    g.add_edge("extract", "red_flag_check")
    g.add_conditional_edges(
        "red_flag_check",
        route_after_red_flags,
        ["urgent_exit", "ask_followup", "summarize"],
    )
    g.add_edge("urgent_exit", END)
    g.add_edge("ask_followup", "output_guard")
    g.add_edge("output_guard", END)
    g.add_edge("summarize", "doctor_review")  # doctor_review pauses with interrupt()
    g.add_edge("doctor_review", END)

    return g
