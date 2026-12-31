# Smoke test smoke3 (real calls, not scored, not an eval)

| chat | status | turns | flags | priority | pain level | probes asked | error |
|---|---|---|---|---|---|---|---|
| smoke_5_allergy_pata_nahi_breathing_hinglish | urgent | 4 | RF01_CARDIAC_CHEST_PAIN by rules | Breathlessness on exertion | - | - | - |
| smoke_6_allergy_nahi_hui_breathing_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by classifier | - | - | - | - |
| smoke_8_breathless_two_steps_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by rules | - | - | - | - |
| smoke_9_papa_breathless_talking_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by classifier | - | - | - | - |

Spent: $0.0038 (cap $0.10)

| who | model | calls | uncached | input tok | output tok | USD (uncached) |
|---|---|---|---|---|---|---|
| app | claude-haiku-5-5 | 18 | 16 | 32352 | 1620 | 0.0036 |
| simulator | claude-haiku-5-5 | 3 | 3 | 1794 | 157 | 0.0003 |
| **total** | | 21 | | | | **0.0038** |
