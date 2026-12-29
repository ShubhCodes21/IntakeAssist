"""Checks on the synthetic seed data and the medicines table."""

import importlib.util
import sys
from pathlib import Path

import psycopg
import pytest
import yaml

from intakeassist.config import get_settings
from intakeassist.rules_schema import load_rules

ROOT = Path(__file__).resolve().parents[1]


def _load_seed_module():
    spec = importlib.util.spec_from_file_location("seed", ROOT / "scripts" / "seed.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["seed"] = module  # dataclasses look the module up while it runs
    spec.loader.exec_module(module)
    return module


seed = _load_seed_module()


@pytest.fixture(scope="module")
def dataset():
    return seed.build_dataset()


# --- patients and visits ---------------------------------------------------


def test_twenty_obviously_synthetic_patients(dataset):
    patients, _ = dataset
    assert [p.patient_id for p in patients] == [f"SYN-{i:03d}" for i in range(1, 21)]
    assert all(p.display_name.startswith("Synthetic Patient ") for p in patients)


def test_age_mix(dataset):
    ages = [p.age for p in dataset[0]]
    assert sum(a < 12 for a in ages) == 2
    assert sum(a >= 50 for a in ages) == 6
    assert all(0 <= a <= 120 for a in ages)


def test_sex_mix(dataset):
    sexes = [p.sex for p in dataset[0]]
    assert sexes.count("F") == 10 and sexes.count("M") == 10


def test_forty_visits_one_to_three_each(dataset):
    patients, visits = dataset
    assert len(visits) == 40
    per_patient = {p.patient_id: 0 for p in patients}
    for v in visits:
        per_patient[v.patient_id] += 1
    assert all(1 <= n <= 3 for n in per_patient.values())


def test_visits_in_the_past_and_unique(dataset):
    _, visits = dataset
    assert all(v.visit_date < seed.REFERENCE_DATE for v in visits)
    keys = [(v.patient_id, v.visit_date) for v in visits]
    assert len(keys) == len(set(keys))  # the idempotence key must be unique


def test_deterministic():
    assert seed.build_dataset() == seed.build_dataset()


def test_no_red_flag_phrase_in_visit_text(dataset):
    ruleset = load_rules(ROOT / "rules" / "rules.yaml")
    phrases = {
        p.lower() for r in ruleset.rules for g in r.match.all_groups() for p in g.all_phrases()
    }
    for v in dataset[1]:
        text = f"{v.chief_complaint} {v.notes}".lower()
        assert not [p for p in phrases if p in text], (v.chief_complaint, v.notes)


@pytest.mark.db
def test_seed_is_idempotent():
    url = get_settings().database_url
    try:
        conn = psycopg.connect(url, connect_timeout=2)
    except psycopg.OperationalError:
        pytest.skip("Postgres not reachable (run `docker compose up -d`)")
    with conn:
        seed.seed(conn)
        assert seed.seed(conn) == (20, 0)  # second run inserts nothing new
        n_patients, n_visits, all_synthetic = conn.execute(
            """
            SELECT (SELECT count(*) FROM patients WHERE patient_id LIKE 'SYN-%%'),
                   (SELECT count(*) FROM past_visits WHERE patient_id LIKE 'SYN-%%'),
                   (SELECT bool_and(is_synthetic) FROM patients)
            """
        ).fetchone()
    assert (n_patients, n_visits, all_synthetic) == (20, 40, True)


# --- medicines.yaml --------------------------------------------------------


@pytest.fixture(scope="module")
def medicines():
    with open(ROOT / "data" / "medicines.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["medicines"]


def test_about_forty_unique_brands(medicines):
    brands = [m["brand"].lower() for m in medicines]
    assert 35 <= len(brands) <= 45
    assert len(brands) == len(set(brands))


def test_generics_are_lowercase_names(medicines):
    for m in medicines:
        assert m["generic"].strip() and m["generic"] == m["generic"].lower(), m


def test_plan_examples_present(medicines):
    table = {m["brand"]: m["generic"] for m in medicines}
    assert table["Dolo 650"] == "paracetamol"
    assert table["Combiflam"] == "ibuprofen + paracetamol"
    assert table["Pan 40"] == "pantoprazole"
    assert table["Glycomet"] == "metformin"
    assert table["Telma"] == "telmisartan"
    assert table["Thyronorm"] == "levothyroxine"
    assert table["Azithral"] == "azithromycin"
    assert table["Allegra"] == "fexofenadine"


def test_header_says_not_prescribing_information():
    head = (ROOT / "data" / "medicines.yaml").read_text(encoding="utf-8")[:300]
    assert "NOT prescribing information" in head
