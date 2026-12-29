"""Tools the intake agent may call: medicine-name normalisation and past visits.

Both are lookups only. `normalize_medication` records what a patient already
takes; it never suggests, chooses or doses a medicine. `get_past_visits` reads the
synthetic `past_visits` table in a read-only transaction.
"""

from __future__ import annotations

import difflib
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

import psycopg
import yaml
from psycopg.rows import dict_row

MEDICINES_PATH = Path(__file__).resolve().parents[2] / "data" / "medicines.yaml"
UNKNOWN = "unknown"

# Fuzzy matching only for inputs at least this long: short words are too easy to
# confuse ("pain" would otherwise match "pan" -> pantoprazole).
FUZZY_MIN_LEN = 5
FUZZY_CUTOFF = 0.8

# Strengths ("650", "500mg", "0.5 mg", "5%") and dosage-form words to strip.
_STRENGTH = re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|µg|g|ml|iu|%)?(?=\s|$)")
_FORM_WORDS = {
    "tablet", "tablets", "tab", "tabs", "capsule", "capsules", "cap", "caps",
    "syrup", "injection", "inj", "drops", "gel", "cream", "strip", "mg", "mcg", "ml",
    "goli", "golia", "goliyan", "dawai", "dawa",
}  # fmt: skip

MAX_VISITS = 20


def _normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[-_/,.()]+", " ", text)
    text = _STRENGTH.sub(" ", text)
    words = [w for w in text.split() if w not in _FORM_WORDS]
    return " ".join(words)


@lru_cache
def _index(path: Path = MEDICINES_PATH) -> dict[str, str]:
    """normalised name -> generic. Brands, full generics and each generic part."""
    with open(path, encoding="utf-8") as f:
        entries = yaml.safe_load(f)["medicines"]
    index: dict[str, str] = {}
    for e in entries:
        generic = e["generic"]
        index[_normalise(generic)] = generic
        for part in generic.split(" + "):
            index.setdefault(_normalise(part), part)
    for e in entries:  # brands win over generic parts if a key ever collides
        index[_normalise(e["brand"])] = e["generic"]
    return index


def medicine_names(path: Path = MEDICINES_PATH) -> set[str]:
    """Every brand and generic name in the table (for output_guard)."""
    with open(path, encoding="utf-8") as f:
        entries = yaml.safe_load(f)["medicines"]
    names = {e["brand"] for e in entries}
    for e in entries:
        names.update(e["generic"].split(" + "))
    return names


def normalize_medication(name: str) -> str:
    """Map what a patient calls a medicine to its generic name, or "unknown".

    Case-insensitive; strips strengths and form words ("Dolo 650 tablet" -> "dolo");
    exact lookup first, then a fuzzy match (difflib) for typos in longer names.
    """
    key = _normalise(name or "")
    if not key:
        return UNKNOWN
    index = _index()
    if key in index:
        return index[key]
    if len(key) >= FUZZY_MIN_LEN:
        close = difflib.get_close_matches(key, index.keys(), n=1, cutoff=FUZZY_CUTOFF)
        if close:
            return index[close[0]]
    return UNKNOWN


def get_past_visits(
    patient_id: str, limit: int = 5, *, conn: psycopg.Connection | None = None
) -> list[dict[str, Any]]:
    """The patient's most recent visits, newest first (read-only query).

    Returns [{"visit_date": "YYYY-MM-DD", "chief_complaint": ..., "notes": ...}].
    Unknown patient -> []. `limit` is clamped to 1..MAX_VISITS.
    """
    limit = max(1, min(int(limit), MAX_VISITS))
    if conn is None:
        from intakeassist.db import get_pool

        with get_pool().connection() as pooled:
            return _query_visits(pooled, patient_id, limit)
    return _query_visits(conn, patient_id, limit)


def _query_visits(conn: psycopg.Connection, patient_id: str, limit: int) -> list[dict[str, Any]]:
    with conn.transaction(), conn.cursor(row_factory=dict_row) as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute(
            """
            SELECT visit_date, chief_complaint, notes
              FROM past_visits
             WHERE patient_id = %s
             ORDER BY visit_date DESC
             LIMIT %s
            """,
            (str(patient_id), limit),
        )
        rows = cur.fetchall()
    return [{**r, "visit_date": r["visit_date"].isoformat()} for r in rows]


# --- Anthropic tool definitions ---------------------------------------------

NORMALIZE_MEDICATION_TOOL: dict[str, Any] = {
    "name": "normalize_medication",
    "description": (
        "Look up the generic name of a medicine the patient says they already take "
        "(brand names such as 'Dolo 650' or 'Glycomet', typos allowed). Returns the "
        "generic name, or 'unknown'. Use only to record current medicines; never to "
        "suggest, choose or dose a medicine."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "The medicine name exactly as the patient wrote it.",
            }
        },
        "required": ["name"],
    },
}

GET_PAST_VISITS_TOOL: dict[str, Any] = {
    "name": "get_past_visits",
    "description": (
        "Get this patient's most recent past clinic visits (date, complaint, notes), "
        "newest first. Use to avoid re-asking known history or to ask about a "
        "follow-up. Returns an empty list for a new patient."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "patient_id": {"type": "string", "description": "Patient id, e.g. SYN-004."},
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": MAX_VISITS,
                "description": "How many visits to return (default 5).",
            },
        },
        "required": ["patient_id"],
    },
}

TOOLS: list[dict[str, Any]] = [NORMALIZE_MEDICATION_TOOL, GET_PAST_VISITS_TOOL]


def call_tool(name: str, args: dict[str, Any]) -> str:
    """Run a tool requested by the model; return its result as a JSON string."""
    if name == "normalize_medication":
        result: Any = {"generic": normalize_medication(str(args.get("name", "")))}
    elif name == "get_past_visits":
        result = {"visits": get_past_visits(str(args["patient_id"]), int(args.get("limit", 5)))}
    else:
        raise ValueError(f"unknown tool: {name!r}")
    return json.dumps(result, ensure_ascii=False)
