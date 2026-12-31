-- Doctor-queue priority level (Task 15b). Idempotent, like the other init files.
-- priority_level = 'priority' (urgent cases are pinned instead); priority_reason is a
-- fixed text, e.g. 'Headache with known high BP'. Set in code, never by an LLM.
ALTER TABLE intake_queue ADD COLUMN IF NOT EXISTS priority_level TEXT;
ALTER TABLE intake_queue ADD COLUMN IF NOT EXISTS priority_reason TEXT;
