# Physician review of eval v2 (recorded 31 Dec 2026)

A practising physician reviewed the v2 review pack (`eval/results/v2/for_doctor.md`) and
the open question in `eval/holdout/for_physician.md` section 2. Her answers reached
Shubh via WhatsApp; this file records them as he relayed them. She has **not** yet seen
section 1 of `eval/holdout/for_physician.md` (the second-layer check's rule descriptions
and the proposed phrase additions).

## Summary ratings (out of 5)

The summaries were numbered in her message differently from `for_doctor.md`; each is
matched here by its content to the saved v2 chat.

| her summary | what it is | for_doctor.md | v2 script | rating |
|---|---|---|---|---|
| 1 | 70-year-old, knee pain (English) | Summary 8 | `elderly_knee_en` | 3 |
| 2 | Hindi, cough | Summary 1 | `hi_cough` | 3 |
| 3 | Hinglish, fever | Summary 4 or 10 (both Hinglish fever; not resolved) | `hg_fever` or `symptoms_only_hinglish` | 4 |
| 4 | English, headaches | Summary 9 | `en_brand_meds` | 2 |
| 5 | Hinglish, "halka" chest pain | Summary 7 | `rf_chest_nahi_nahi_hinglish` | 4 |

**Why Summary 4 got 2/5:** the patient has high BP, so the note should not read as just
a headache. A 5/5 note would say: headache in the frontal and temporal region for 1 week,
and that the patient also has high BP.

## Answers to the questions

| question | her answer | what changed (Task 15) |
|---|---|---|
| (a) Required / optional field split | OK. | Nothing. |
| (b) Unclear answer to a safety question | Ask once more. | The same approved probe question is repeated once, with no new text; a second unclear answer is a full hit. |
| (c) RF04 v0.3.1 patient wordings | Confirmed. | Marked physician-confirmed in rules.yaml (v0.4). |
| (d) "allergy" alone as a trigger | Yes: only "allergic reaction" / "allergy ho gayi" should count. | Bare "allergy" / "एलर्जी" removed as an RF04 trigger; "allergic reaction", "allergy ho gayi" and close forms kept. |
| (e) Breathlessness + blurred vision + "mujhe kuch ho jayega" (for_physician.md section 2) | Treat as an emergency. | RF03 gets a combo: breathing difficulty + blurred vision + a feeling that something bad will happen, all three required. |

**Summary note (reason for the 2/5):** the summarize prompt now opens the note with the
complaint, site and duration together with all known conditions, uses anatomical site
terms only when they directly match the patient's words, and never names a suspected
diagnosis.

All of these changes came after the eval runs, which are frozen. No eval run measures
them; they are checked by mocked tests only.
