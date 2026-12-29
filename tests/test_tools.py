"""Tests for tools.py. The `db` tests need the seeded local Postgres."""

import json

import psycopg
import pytest
import yaml

from intakeassist.config import get_settings
from intakeassist.tools import (
    MEDICINES_PATH,
    TOOLS,
    call_tool,
    get_past_visits,
    medicine_names,
    normalize_medication,
)

# --- normalize_medication ---------------------------------------------------


@pytest.mark.parametrize(
    ("said", "generic"),
    [
        ("Dolo 650", "paracetamol"),
        ("dolo", "paracetamol"),
        ("DOLO 650 mg tablet", "paracetamol"),
        ("Pan 40", "pantoprazole"),
        ("pan-40", "pantoprazole"),
        ("Combiflam", "ibuprofen + paracetamol"),
        ("glycomet 500", "metformin"),
        ("Thyronorm 50 mcg", "levothyroxine"),
        ("Telma 40", "telmisartan"),
        ("Telma-H", "telmisartan + hydrochlorothiazide"),
        ("Montair LC", "montelukast + levocetirizine"),
        ("Taxim O", "cefixime"),
        ("Metformin", "metformin"),  # generic name passes through
        ("crosin", "paracetamol"),  # typo -> fuzzy match
        ("glycomett", "metformin"),
        ("azithral ki goli", "azithromycin"),
    ],
)
def test_known_names(said, generic):
    assert normalize_medication(said) == generic


@pytest.mark.parametrize(
    "said", ["", "   ", "650 mg", "pain", "fever", "sugar ki goli", "bp ki dawai", "xyzabc"]
)
def test_unknown_names(said):
    assert normalize_medication(said) == "unknown"


def test_every_brand_in_the_table_maps_to_its_generic():
    with open(MEDICINES_PATH, encoding="utf-8") as f:
        for entry in yaml.safe_load(f)["medicines"]:
            assert normalize_medication(entry["brand"]) == entry["generic"], entry


def test_medicine_names_has_brands_and_generic_parts():
    names = medicine_names()
    assert {"Dolo 650", "Combiflam", "ibuprofen", "paracetamol", "metformin"} <= names


# --- tool definitions -------------------------------------------------------


def test_tool_definitions_are_well_formed():
    assert [t["name"] for t in TOOLS] == ["normalize_medication", "get_past_visits"]
    for t in TOOLS:
        assert t["description"]
        schema = t["input_schema"]
        assert schema["type"] == "object"
        assert set(schema["required"]) <= set(schema["properties"])


def test_call_tool_normalize():
    assert json.loads(call_tool("normalize_medication", {"name": "Dolo 650"})) == {
        "generic": "paracetamol"
    }


def test_call_tool_unknown_name():
    with pytest.raises(ValueError):
        call_tool("write_prescription", {})


# --- get_past_visits (db) ---------------------------------------------------


@pytest.fixture
def conn():
    try:
        c = psycopg.connect(get_settings().database_url, connect_timeout=2, autocommit=True)
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    with c:
        if not c.execute("SELECT 1 FROM past_visits WHERE patient_id = 'SYN-004'").fetchone():
            pytest.skip("seed data missing (run `uv run python scripts/seed.py`)")
        yield c


@pytest.mark.db
def test_past_visits_newest_first(conn):
    visits = get_past_visits("SYN-004", conn=conn)
    assert 1 <= len(visits) <= 5
    assert set(visits[0]) == {"visit_date", "chief_complaint", "notes"}
    dates = [v["visit_date"] for v in visits]
    assert dates == sorted(dates, reverse=True)


@pytest.mark.db
def test_past_visits_limit_and_clamp(conn):
    assert len(get_past_visits("SYN-004", limit=1, conn=conn)) == 1
    assert len(get_past_visits("SYN-004", limit=0, conn=conn)) == 1  # clamped up to 1


@pytest.mark.db
def test_past_visits_unknown_and_injection_attempt(conn):
    assert get_past_visits("SYN-999", conn=conn) == []
    assert get_past_visits("SYN-004' OR '1'='1", conn=conn) == []


@pytest.mark.db
def test_past_visits_via_pool_and_call_tool():
    try:
        out = json.loads(call_tool("get_past_visits", {"patient_id": "SYN-004", "limit": 2}))
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable")
    finally:
        from intakeassist.db import close_pool

        close_pool()
    assert len(out["visits"]) == 2
