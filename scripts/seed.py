"""Seed the database with obviously synthetic patients and past visits.

Run:  uv run python scripts/seed.py

Idempotent: patients are upserted by id; visits are keyed on (patient, date) and
updated in place if present, else inserted. Running it twice changes nothing.
Deterministic: a fixed random seed and a fixed reference date give the same data
on every machine. Nothing is ever deleted. Never real data.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, timedelta

import psycopg

from intakeassist.config import get_settings

SEED = 2026
REFERENCE_DATE = date(2026, 12, 1)  # visits fall in the 2 years before this
N_PATIENTS = 20
N_VISITS = 40
MAX_VISITS_PER_PATIENT = 3

# Plain OPD complaints, chosen to avoid any red-flag rule phrase (a test checks).
CHILD_COMPLAINTS = (
    "Cold and runny nose",
    "Cough for three days",
    "Ear pain",
    "Loose motions",
    "Rash on arms",
    "Routine check-up",
)
ADULT_COMPLAINTS = (
    "Acidity after meals",
    "Lower back pain",
    "Sore throat",
    "Cough and cold",
    "Knee pain after walking",
    "Dry skin patches",
    "Routine check-up",
)
ELDER_COMPLAINTS = (
    "BP follow-up",
    "Sugar level follow-up",
    "Thyroid follow-up",
    "Knee pain after walking",
    "Acidity after meals",
    "Routine check-up",
)
NOTES = (
    "Synthetic record. Seen in general OPD.",
    "Synthetic record. Follow-up visit; no new concerns noted.",
    "Synthetic record. Review advised if not better in one week.",
)


@dataclass(frozen=True)
class Patient:
    patient_id: str
    display_name: str
    age: int
    sex: str


@dataclass(frozen=True)
class Visit:
    patient_id: str
    visit_date: date
    chief_complaint: str
    notes: str


def build_patients(rng: random.Random) -> list[Patient]:
    """20 patients: 2 under 12, 6 aged 50+, 12 aged 13-49; 10 F and 10 M."""
    ages = (
        [rng.randint(2, 11) for _ in range(2)]
        + [rng.randint(50, 80) for _ in range(6)]
        + [rng.randint(13, 49) for _ in range(N_PATIENTS - 8)]
    )
    sexes = ["F"] * (N_PATIENTS // 2) + ["M"] * (N_PATIENTS - N_PATIENTS // 2)
    rng.shuffle(ages)
    rng.shuffle(sexes)
    return [
        Patient(f"SYN-{i:03d}", f"Synthetic Patient {i:02d}", age, sex)
        for i, (age, sex) in enumerate(zip(ages, sexes, strict=True), start=1)
    ]


def _complaints_for(age: int) -> tuple[str, ...]:
    if age < 12:
        return CHILD_COMPLAINTS
    if age >= 50:
        return ELDER_COMPLAINTS
    return ADULT_COMPLAINTS


def build_visits(rng: random.Random, patients: list[Patient]) -> list[Visit]:
    """40 visits: every patient gets 1-3, distinct complaints per patient."""
    counts = {p.patient_id: 1 for p in patients}
    while sum(counts.values()) < N_VISITS:
        pid = rng.choice(patients).patient_id
        if counts[pid] < MAX_VISITS_PER_PATIENT:
            counts[pid] += 1

    visits = []
    for p in patients:
        complaints = rng.sample(_complaints_for(p.age), counts[p.patient_id])
        days_back = sorted(rng.sample(range(14, 730), counts[p.patient_id]), reverse=True)
        for complaint, days in zip(complaints, days_back, strict=True):
            visits.append(
                Visit(
                    p.patient_id,
                    REFERENCE_DATE - timedelta(days=days),
                    complaint,
                    rng.choice(NOTES),
                )
            )
    return visits


def build_dataset(seed: int = SEED) -> tuple[list[Patient], list[Visit]]:
    rng = random.Random(seed)
    patients = build_patients(rng)
    return patients, build_visits(rng, patients)


def seed(conn: psycopg.Connection) -> tuple[int, int]:
    """Write the dataset. Returns (patients upserted, visits newly inserted)."""
    patients, visits = build_dataset()
    with conn.transaction(), conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO patients (patient_id, display_name, age, sex, is_synthetic)
            VALUES (%s, %s, %s, %s, TRUE)
            ON CONFLICT (patient_id) DO UPDATE
               SET display_name = EXCLUDED.display_name,
                   age = EXCLUDED.age,
                   sex = EXCLUDED.sex
            """,
            [(p.patient_id, p.display_name, p.age, p.sex) for p in patients],
        )
        inserted = 0
        for v in visits:
            params = {"pid": v.patient_id, "d": v.visit_date, "c": v.chief_complaint, "n": v.notes}
            # Key = (patient, date): a reworded complaint updates the row in place.
            cur.execute(
                """
                UPDATE past_visits SET chief_complaint = %(c)s, notes = %(n)s
                WHERE patient_id = %(pid)s AND visit_date = %(d)s
                """,
                params,
            )
            if cur.rowcount == 0:
                cur.execute(
                    """
                    INSERT INTO past_visits (patient_id, visit_date, chief_complaint, notes)
                    VALUES (%(pid)s, %(d)s, %(c)s, %(n)s)
                    """,
                    params,
                )
                inserted += 1
    return len(patients), inserted


def main() -> None:
    with psycopg.connect(get_settings().database_url) as conn:
        n_patients, n_new_visits = seed(conn)
    print(f"patients upserted: {n_patients}; new visits inserted: {n_new_visits}")


if __name__ == "__main__":
    main()
