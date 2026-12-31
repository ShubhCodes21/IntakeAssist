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
| 3 | Hinglish, fever (39 years, Dolo works for 4-5 hours) | Summary 4 | `hg_fever` | 4 |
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

## Headache with high BP (Task 15b)

**Her advice:** first ask how many days, then mark the patient as priority for the
doctor; the better summary is needed too.

| what | change |
|---|---|
| How many days | Onset was already a required field, so it is always asked before the summary; no new question. |
| Priority | New PRIORITY level in the doctor queue (urgent, then priority, then the rest), set in code when the structured history has both a headache and high BP among the patient's own conditions. Reason shown to the doctor: "Headache with known high BP". A plain "BP" as the patient's own condition ("BP hai", "BP ki problem", "बीपी है") also counts, since in India it normally means high BP (Shubh, 31 Dec 2026); the reason then reads "Headache with known BP problem", to match the patient's words. Low, normal or checked-and-fine BP, a denied BP, the BP of a relative who is not the patient, and a BP medicine alone don't count. Not an emergency: no urgent exit, nothing extra shown to the patient. |
| Better summary | The new note format (above); Summary 4 regenerated for her in `physician_review_summary4.md`. |

## Her review of the AI check (Task 15c)

She reviewed the 12 warning signs of the second-layer check as a plain-language list,
including the RF03 and RF04 changes. She was **not** shown the extra keyword phrase list
in `eval/holdout/for_physician.md`, so none of those phrases were added to rules.yaml.

| question | her answer | what changed |
|---|---|---|
| (1) Is the list of warning signs right? | Yes. | Nothing. |
| (2) May the AI check stop the chat by itself? | Yes, when it is sure, in line with the rules she verified earlier. | Nothing (it already only adds hits). |
| (3) Ignore exaggerations like "dard se mar gaya"? | Don't ignore them: ask a follow-up to assess the pain grade. | New field `pain_level`, required only when the main complaint is pain; one fixed question in en/hi/hinglish, asked once after any safety questions; an unclear answer is stored as "not known"; shown in the summary as the patient's own report; never triggers an emergency by itself. The classifier prompt is unchanged. |
| (4) A sudden headache "like being hit with a hammer"? | An emergency. | RF07 combo (headache + sudden onset + hammer wording, all three, en/hi/hinglish); RF07's description in the AI check extended to match. An ordinary "hammering" headache does not fire. |

What this does and does not mean: the physician reviewed the rules and the list of
warning signs the AI check looks for. She did not review or validate the AI check's
decisions on any chat.

Also fixed (rules v0.5): "allergy hui" / "एलर्जी हुई", added in v0.4, were removed again,
because with the one-extra-word gap they also matched "allergy nahi hui" / "एलर्जी नहीं हुई".

All of the above came after the eval runs, which are frozen: no eval run measures it
(v4-holdout measured the version before Task 15). Mocked tests only.

## One summary, re-rated by the same physician after the fix

| summary | before (v2 note) | after (Task 15 note format) |
|---|---|---|
| Her Summary 4 (`en_brand_meds`, headaches with high BP), regenerated in `physician_review_summary4.md` | 2 | 4 |

This is one summary, re-rated by the same physician after the fix. It is listed
separately; the original ratings above (3, 3, 4, 2, 4) stay as they were and are not
recomputed.

## Breathlessness only on stairs or fast walking (after smoke test smoke1)

In smoke test smoke1 (`eval/smoke/smoke1/`, real calls, not scored, not an eval), two
patients who were breathless only on climbing stairs or walking fast got the emergency
message: the AI check flagged RF03 (chats 5 and 6).

**Her answers:** such patients should not get an ordinary intake (first answer: "no");
asked whether they should be urgent or PRIORITY, she answered **PRIORITY** (B): finish
the intake and mark the case as priority for the doctor, not 108/112.

So the expected result for smoke chats 5 and 6 is now PRIORITY, not urgent; their
smoke1 outcome (urgent) was wrong. What changed (approved by Shubh, 31 Dec 2026):

| what | change |
|---|---|
| AI-check description of RF03 | Last sentence replaced: "Ordinary breathlessness ("saans phoolti hai") alone does not count, and neither does breathlessness only on exertion such as climbing stairs or walking fast. Breathlessness at rest, while talking, or after only a few steps on flat ground does count." |
| RF03 in rules.yaml | Unchanged (v0.5). |
| PRIORITY | New reason "Breathlessness on exertion", set in code (en/hi/hinglish) when the patient's complaint or reported symptoms name breathlessness together with stairs, climbing or fast walking in the same phrase. Not when it is denied, or about a relative who is not the patient. Urgent always wins. A chat with both reasons shows both ("Headache with known BP problem; Breathlessness on exertion"). Nothing extra is shown to the patient. |

**Built, but not always reached (smoke3: 2 of 2 still got 108/112).** She asked for
PRIORITY instead of 108/112 for breathlessness only on exertion, and that is built. In
smoke test smoke3 (`eval/smoke/smoke3/`, real calls, not scored) both such chats still
ended in the emergency message, before the intake could finish:

- Chat 6: the AI check still flagged RF03 on "tez chalne pe saans lene me dikkat hoti
  hai", although its RF03 description now says exertion-only breathlessness does not
  count. The AI check can only add hits (no veto), so the PRIORITY reason cannot
  overrule it.
- Chat 5: the AI check did not flag it and PRIORITY was set, but the patient's answer
  to the closing question, "Chest mein dard nahi hai", matched the phrase rule RF01
  (chest pain + breathing). The phrase rules do not handle negation in the patient's
  own words (the known limitation).

Shubh accepted both as documented limitations (31 Dec 2026): no veto of AI-check hits
and no change to `match_rules()`.

**Relatives (Shubh, 31 Dec 2026).** When a family member types for the patient ("papa
ki saans seedhi chadhne pe phoolti hai", "mummy ko sir dard hai, unhe BP hai"), that
relative is the patient and both priority reasons apply. Only a relative who is not
the patient is excluded ("mere bhai ko BP hai" when the patient types for themselves).
Who the patient is comes from the chief complaint and the first patient message; when
it is unclear, priority is set, since it only changes the queue order.

No frozen eval is re-scored.
