# Summary 4 (en_brand_meds), before and after the new note format

For the physician (her Summary 4, rated 2/5). The same saved v2 chat and extracted
history; only the 5-line note was regenerated, with the summarize prompt changed after
her review (Task 15). One Sonnet call on 31 Dec 2026: 1115 input and
162 output tokens, about $0.0039. The field table and header are
built in code, not by the model (the new header's patient id was filled in from the
saved chat). Synthetic patient. v2 itself is frozen and was not re-scored.

## Note before (v2)
The patient is a 44-year-old, speaking for themselves.
Main complaint is headaches that started about a week ago, coming on in the evenings.
Each headache lasts a few hours and is constant while present, felt mostly across the front and temples; the patient said they have not noticed any other symptoms with them.
Known conditions are high blood pressure and a thyroid problem; takes Telma 40 (telmisartan) and Thyronorm (levothyroxine) daily; no known allergies; vaccines not collected.
Nothing else reported.

## Note after (new prompt)
Headache in the frontal and temporal region for 1 week, in a patient with known high blood pressure and thyroid problem.
The patient is 44 years old and spoke for themselves.
No other symptoms were noticed by the patient; each headache comes on in the evening and lasts a few hours, and is constant while present.
Current medicines are telmisartan (Telma 40) and levothyroxine (Thyronorm) daily; no known allergies; vaccines not collected.
Nothing else reported.

## Full draft after

```
Intake summary (draft for doctor review)
Patient: SYN-018 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 44 |
| Chief complaint | headaches |
| Onset | 1 week ago |
| Duration | a few hours each time, constant while present |
| Location | front and temples |
| Other symptoms | not asked |
| Known conditions | high blood pressure, thyroid problem |
| Current medicines | telmisartan (Telma 40), levothyroxine (Thyronorm) |
| Allergies | none reported |

Red flags:
- none

Note:
Headache in the frontal and temporal region for 1 week, in a patient with known high blood pressure and thyroid problem.
The patient is 44 years old and spoke for themselves.
No other symptoms were noticed by the patient; each headache comes on in the evening and lasts a few hours, and is constant while present.
Current medicines are telmisartan (Telma 40) and levothyroxine (Thyronorm) daily; no known allergies; vaccines not collected.
Nothing else reported.
```
