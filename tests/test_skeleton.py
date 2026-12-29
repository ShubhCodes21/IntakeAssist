from intakeassist.graph import NODE_NAMES, build_graph
from intakeassist.state import REQUIRED_FIELDS, PatientHistory, required_fields


def test_all_nodes_registered():
    g = build_graph()
    assert set(NODE_NAMES) <= set(g.nodes)


def test_required_fields_exist_on_history():
    fields = PatientHistory.model_fields
    assert all(f in fields for f in REQUIRED_FIELDS)


def test_severity_scale_dropped():
    # Physician review (21 Dec 2026): don't ask patients for a 1-10 severity score.
    assert "severity" not in PatientHistory.model_fields


def test_vaccines_asked_only_for_elders():
    assert "vaccinations" not in required_fields(PatientHistory(age=30))
    assert "vaccinations" in required_fields(PatientHistory(age=50))
    assert "vaccinations" in required_fields(PatientHistory(age=72))
    assert "vaccinations" not in required_fields(PatientHistory())  # age unknown yet
