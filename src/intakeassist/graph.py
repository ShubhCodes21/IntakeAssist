"""Builds the LangGraph StateGraph.

Nodes are registered here. EDGES AND ROUTING ARE YOURS TO WRITE BY HAND (Shubh):
see the TODO block in build_graph().
"""

from __future__ import annotations

from langgraph.graph import StateGraph

from intakeassist import nodes
from intakeassist.state import IntakeState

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

    # ------------------------------------------------------------------
    # TODO (Shubh, by hand): edges and routing
    #   - entry point -> detect_language
    #   - detect_language -> extract -> red_flag_check
    #   - conditional edge after red_flag_check: hit -> urgent_exit, else route
    #   - route(state): missing_fields and turn_count < max_turns -> ask_followup,
    #                   otherwise -> summarize
    #   - ask_followup -> output_guard -> wait for patient (interrupt) -> detect_language
    #   - summarize -> doctor_review -> END ; urgent_exit -> END
    # Decide: where the patient-reply interrupt lives (interrupt() inside a node, or
    # interrupt_before on a node at compile time) and be ready to explain why.
    # ------------------------------------------------------------------

    return g
