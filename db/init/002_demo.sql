-- Public demo (Task 13). Idempotent: the app also runs every file in db/init at startup,
-- so an existing database gets these without recreating the volume.

-- Visitor isolation: each browser session has a random owner id. 'example' = the seeded
-- synthetic examples every visitor sees (read-only). NULL = created outside demo mode.
ALTER TABLE intake_queue ADD COLUMN IF NOT EXISTS owner_id TEXT;
CREATE INDEX IF NOT EXISTS intake_queue_owner_idx ON intake_queue (owner_id);

-- Spend cap: one row per uncached LLM call (tokens x price from the settings).
CREATE TABLE IF NOT EXISTS llm_usage (
    id            BIGSERIAL PRIMARY KEY,
    model         TEXT NOT NULL,
    input_tokens  INT NOT NULL,
    output_tokens INT NOT NULL,
    usd           NUMERIC(12, 6) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS llm_usage_created_idx ON llm_usage (created_at);
