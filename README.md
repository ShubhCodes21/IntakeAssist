# IntakeAssist

A LangGraph agent that takes a patient's pre-consultation history in English, Hindi or Hinglish, stops at once on red flags using deterministic rules, and hands a structured summary to a doctor for approval.

**Synthetic data only. Not for diagnosis or treatment.** The red-flag rules in `rules/rules.yaml` are sourced from public emergency guidance and were reviewed by a practising physician (Dec 2026). Reviewed, not clinically validated.

## Status

Work in progress (started Nov 2026).

| Part | State |
| --- | --- |
| `rules/rules.yaml` (12 rules, sourced, bilingual) | v0.3, physician-reviewed (no open questions) |
| State model (`state.py`) | Done |
| Nodes (`nodes.py`) | Stubs |
| Rule engine (`rule_engine.py`) | Not started (written by hand) |
| Graph edges/routing (`graph.py`) | Not started (written by hand) |
| Checkpointer, tools, guard, UI, eval | Not started |

## Run locally

```bash
cp .env.example .env              # add your Anthropic key
docker compose up -d              # Postgres 16 + pgvector on localhost:5434
uv sync                           # or: pip install -e . pytest ruff
uv run pytest
```

## Layout

```
rules/rules.yaml          red-flag rules + fixed urgent messages
db/init/001_schema.sql    synthetic past visits, audit log, queue, doctor reviews
src/intakeassist/
  state.py                IntakeState, PatientHistory, RedFlagHit
  rules_schema.py         validates rules.yaml
  rule_engine.py          match_rules(), hand-written
  nodes.py                graph nodes
  graph.py                StateGraph; edges hand-written
tests/
```
