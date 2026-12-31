# Smoke test smoke1 (real calls, not scored, not an eval)

| chat | status | turns | flags | priority | pain level | probes asked | error |
|---|---|---|---|---|---|---|---|
| smoke_1_headache_bp_hinglish | awaiting_doctor | 6 | - | Headache with known BP problem | medium | - | - |
| smoke_2_back_pain_mar_gaya_hinglish | awaiting_doctor | 5 | - | - | very severe, unable to sleep or do daily work | - | - |
| smoke_3_hammer_headache_hi | urgent | 1 | RF07_SUBARACHNOID_HAEMORRHAGE by rules | - | - | - | - |
| smoke_4_chest_unclear_probe_hinglish | awaiting_doctor | 7 | RF01_CARDIAC_CHEST_PAIN (partial) by rules | - | halka (mild) | RF01_CARDIAC_CHEST_PAIN:0, RF01_CARDIAC_CHEST_PAIN:1 | - |
| smoke_5_allergy_pata_nahi_breathing_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by classifier | - | - | - | - |
| smoke_6_allergy_nahi_hui_breathing_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by classifier | - | - | - | - |
| smoke_7_breathless_blur_doom_hinglish | urgent | 1 | RF03_SEVERE_BREATHLESSNESS by rules | - | - | - | - |

Spent: $0.0276 (cap $0.15)

| who | model | calls | uncached | input tok | output tok | USD (uncached) |
|---|---|---|---|---|---|---|
| app | claude-haiku-5-5 | 62 | 60 | 111492 | 5779 | 0.0138 |
| app | claude-sonnet-5-5 | 3 | 3 | 4091 | 452 | 0.0127 |
| simulator | claude-haiku-5-5 | 12 | 12 | 8207 | 539 | 0.0011 |
| **total** | | 77 | | | | **0.0276** |
