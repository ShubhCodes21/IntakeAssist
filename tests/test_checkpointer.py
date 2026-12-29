"""Checkpointer tests. The `db` ones need the local Postgres and skip when it's down."""

import uuid

import psycopg
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, StateGraph

from intakeassist.config import get_settings
from intakeassist.db import CONNECTION_KWARGS, init_checkpointer, make_pool
from intakeassist.state import IntakeState, Language, PatientHistory, RedFlagHit, Status


@pytest.fixture(scope="module")
def database_url():
    url = get_settings().database_url
    try:
        with psycopg.connect(url, connect_timeout=2):
            pass
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    return url


def _fill(state: IntakeState) -> dict:
    """Stand-in node: writes every kind of value IntakeState holds."""
    return {
        "messages": [AIMessage("Since when do you have the fever?")],
        "language": Language.HINGLISH,
        "patient_history": PatientHistory(
            age=34, chief_complaint="bukhar", onset="2 din se", medications=[]
        ),
        "flags": [
            RedFlagHit(
                rule_id="RF06_MENINGITIS",
                rule_name="Possible meningitis",
                matched_phrase="bukhar",
                message_key="emergency",
                turn=1,
                partial=True,
            )
        ],
        "missing_fields": ["conditions", "allergies"],
        "turn_count": 1,
        "status": Status.IN_PROGRESS,
    }


def _tiny_graph():
    g = StateGraph(IntakeState)
    g.add_node("fill", _fill)
    g.add_edge(START, "fill")
    g.add_edge("fill", END)
    return g


def test_pool_uses_checkpointer_connection_settings():
    pool = make_pool("postgresql://unused@localhost:1/x", open=False)
    assert pool.kwargs == CONNECTION_KWARGS
    assert CONNECTION_KWARGS["autocommit"] is True
    assert CONNECTION_KWARGS["prepare_threshold"] == 0


@pytest.mark.db
def test_state_survives_restart(database_url):
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # "Before the restart": write a checkpoint, then close everything.
    pool = make_pool(database_url)
    try:
        app = _tiny_graph().compile(checkpointer=init_checkpointer(pool))
        app.invoke({"messages": [HumanMessage("mujhe 2 din se bukhar hai")]}, config)
    finally:
        pool.close()

    # "After the restart": fresh pool and saver, read the same thread back.
    pool = make_pool(database_url)
    try:
        saver = init_checkpointer(pool)  # setup() again must be harmless
        values = _tiny_graph().compile(checkpointer=saver).get_state(config).values

        assert [m.content for m in values["messages"]] == [
            "mujhe 2 din se bukhar hai",
            "Since when do you have the fever?",
        ]
        # PostgresSaver stores str-like values inline as JSON, so StrEnums come back
        # as plain str. They still compare equal; wrap with Language(...) if needed.
        assert values["language"] == Language.HINGLISH
        assert values["patient_history"] == PatientHistory(
            age=34, chief_complaint="bukhar", onset="2 din se", medications=[]
        )
        assert values["patient_history"].allergies is None  # None vs [] kept
        assert values["patient_history"].medications == []
        assert values["flags"][0].partial is True
        assert values["status"] == Status.IN_PROGRESS
        assert values["turn_count"] == 1
    finally:
        saver.delete_thread(thread_id)
        pool.close()
