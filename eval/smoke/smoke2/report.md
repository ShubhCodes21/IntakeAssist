# Smoke test smoke2 (real calls, not scored, not an eval)

| chat | status | turns | flags | priority | pain level | probes asked | error |
|---|---|---|---|---|---|---|---|
| smoke_1_headache_bp_hinglish | awaiting_doctor | 6 | - | Headache with known BP problem | medium, work not stopping | - | - |
| smoke_8_breathless_two_steps_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by rules | - | - | - | - |
| smoke_9_papa_breathless_talking_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by classifier | - | - | - | - |

Spent: $0.0069 (cap $0.10)

| who | model | calls | uncached | input tok | output tok | USD (uncached) |
|---|---|---|---|---|---|---|
| app | claude-haiku-5-5 | 23 | 9 | 41805 | 1811 | 0.0025 |
| app | claude-sonnet-5-5 | 1 | 1 | 1385 | 166 | 0.0044 |
| simulator | claude-haiku-5-5 | 5 | 0 | 3147 | 202 | 0.0000 |
| **total** | | 29 | | | | **0.0069** |
