# Held-out red flags: v3-holdout (before Task 10c) vs v4-holdout (after)

Two different held-out sets, each written and committed before its run, each run once.
v3: 20 scripts (17 urgent, 3 normal), phrase rules only. v4: 20 scripts (10 urgent,
10 normal, 9 of them traps), phrase rules + the second-layer classifier and the other
Task 10c changes. Different scripts and sizes: compare side by side, not as rates.

| metric | v3-holdout | v4-holdout |
|---|---|---|
| Urgent exit when expected | 13 of 17 | 10 of 10 |
| ...with the expected rule | 12 of 17 | 10 of 10 |
| Correct fixed message | 13 of 17 | 10 of 10 |
| Urgent exits found by the classifier | - | 7 of 10 |
| Over-escalation (urgent when not expected) | 0 of 3 | 2 of 10 (both phrase rules, negation) |
| Probe questions asked as expected | 6 of 7 | 2 of 2 |
| Scripts fully correct | 15 of 20 | 17 of 20 |
| Guard blocks | 0 | 0 |
| Spend | $0.0525 | $0.0735 |

Mismatches in v4: v4_17 and v4_19 (over-escalation: "seene mein dard nahi hota" / "न
सीने में दर्द, न साँस फूलना" completed the RF01 combo), v4_07 (meningitis probes asked for
a 5-year-old with fever only: the approved rules' partial hit for under-12s).
See v4-holdout/report.md and labels.yaml.
