from intakeassist.graph import NODE_NAMES, build_graph
from intakeassist.state import (
    OPTIONAL_FIELDS,
    REQUIRED_FIELDS,
    PatientHistory,
    missing_fields,
    optional_missing,
    required_fields,
)

LIST_FIELDS = ("conditions", "medications", "allergies", "associated_symptoms")


def _complete(**overrides) -> PatientHistory:
    data = {
        "age": 30,
        "chief_complaint": "cough",
        "onset": "3 days ago",
        "duration": "ongoing",
        "location": "chest",
        "associated_symptoms": [],
        "conditions": [],
        "medications": [],
        "allergies": [],
    }
    data.update(overrides)
    return PatientHistory(**data)


def _missing_any(history: PatientHistory) -> list[str]:
    return missing_fields(history) + optional_missing(history)


def test_all_nodes_registered():
    g = build_graph()
    assert set(NODE_NAMES) <= set(g.nodes)


def test_required_fields_exist_on_history():
    fields = PatientHistory.model_fields
    assert all(f in fields for f in REQUIRED_FIELDS)
    assert all(f in fields for f in OPTIONAL_FIELDS)
    assert not set(REQUIRED_FIELDS) & set(OPTIONAL_FIELDS)


def test_severity_scale_dropped():
    # Physician review (21 Dec 2026): don't ask patients for a 1-10 severity score.
    assert "severity" not in PatientHistory.model_fields


def test_vaccines_asked_only_for_elders():
    assert "vaccinations" not in required_fields(PatientHistory(age=30))
    assert "vaccinations" in required_fields(PatientHistory(age=50))
    assert "vaccinations" in required_fields(PatientHistory(age=72))
    assert "vaccinations" not in required_fields(PatientHistory())  # age unknown yet


def test_required_fields_are_the_agreed_six():
    assert REQUIRED_FIELDS == (
        "age",
        "chief_complaint",
        "onset",
        "conditions",
        "medications",
        "allergies",
    )


def test_optional_fields_are_the_agreed_three():
    assert OPTIONAL_FIELDS == ("duration", "location", "associated_symptoms")


def test_empty_history_misses_everything():
    h = PatientHistory()
    assert missing_fields(h) == list(REQUIRED_FIELDS)  # no vaccinations: age unknown
    assert optional_missing(h) == list(OPTIONAL_FIELDS)


def test_list_none_missing_empty_list_filled():
    for name in LIST_FIELDS:
        assert name in _missing_any(_complete(**{name: None})), name
        assert name not in _missing_any(_complete(**{name: []})), name


def test_blank_strings_are_missing():
    for name in ("chief_complaint", "onset", "duration", "location"):
        for blank in ("", "  "):
            assert name in _missing_any(_complete(**{name: blank})), (name, blank)


def test_age_zero_counts_as_filled():
    assert "age" not in missing_fields(_complete(age=0))


def test_vaccinations_none_vs_empty_at_55():
    assert "vaccinations" in missing_fields(_complete(age=55))
    assert "vaccinations" not in missing_fields(_complete(age=55, vaccinations=[]))


def test_complete_history_has_nothing_missing():
    h = _complete()
    assert missing_fields(h) == []
    assert optional_missing(h) == []


def test_no_known_allergies_removed():
    # Allergies use None = not asked / [] = none, so the separate flag was dropped.
    assert "no_known_allergies" not in PatientHistory.model_fields
