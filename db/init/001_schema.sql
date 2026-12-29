-- Runs once when the Postgres volume is first created.
-- LangGraph's checkpointer creates its own tables via PostgresSaver.setup(); not here.

-- Synthetic patients and past visits, for the get_past_visits tool. Never real data.
CREATE TABLE IF NOT EXISTS patients (
    patient_id   TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    age          INT,
    sex          TEXT,
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_synthetic)
);

CREATE TABLE IF NOT EXISTS past_visits (
    visit_id        BIGSERIAL PRIMARY KEY,
    patient_id      TEXT NOT NULL REFERENCES patients(patient_id),
    visit_date      DATE NOT NULL,
    chief_complaint TEXT,
    notes           TEXT
);

-- One row per red-flag hit. Written by red_flag_check/urgent_exit.
CREATE TABLE IF NOT EXISTS red_flag_audit (
    id             BIGSERIAL PRIMARY KEY,
    thread_id      TEXT NOT NULL,
    rule_id        TEXT NOT NULL,
    matched_phrase TEXT,
    turn           INT,
    rules_version  TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Triage queue; urgent cases are pinned to the top.
CREATE TABLE IF NOT EXISTS intake_queue (
    thread_id  TEXT PRIMARY KEY,
    patient_id TEXT,
    status     TEXT NOT NULL,
    pinned     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Doctor review results: final approved summary plus the diff from the draft.
CREATE TABLE IF NOT EXISTS doctor_reviews (
    thread_id     TEXT PRIMARY KEY,
    draft_summary TEXT NOT NULL,
    final_summary TEXT NOT NULL,
    diff          TEXT,
    reviewed_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
