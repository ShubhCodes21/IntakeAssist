# IntakeAssist

A clinic intake agent for a general OPD. It takes a patient's history before the
consultation in English, Hindi or Hinglish. It stops at once with a fixed emergency
message when deterministic red-flag rules fire, or when a second, add-only AI check
recognises a warning sign the phrase rules missed. Otherwise it hands a structured
summary to a doctor, who edits and approves it.

**Synthetic data only. Not for diagnosis.** The bot never diagnoses, suggests
medicines or gives doses. The red-flag rules in `rules/rules.yaml` come from public
emergency guidance (NHS pages, cited per rule). Its red-flag rules and the list of
warning signs its AI check looks for were reviewed by a practising physician
(December 2026); she did not review or validate the AI check's decisions on any chat.

## Live demo

**<https://intakeassist-demo.onrender.com/>**

- An access code is needed; it is available on request.
- The first load can take about a minute: the free hosting sleeps when idle.
- It is a demo with synthetic patients only. Not a medical service: do not enter real
  health information. In an emergency call 108 or 112.

## Screenshots

Taken locally with the mock API (`scripts/ui_mock_api.py`): the real app and graph with
a scripted fake LLM, so the bot's questions and the summary note are canned demo text.
The emergency message and the pain question are the real approved texts.

| Home | Patient chat |
|---|---|
| ![Home page with the four synthetic scenarios](docs/screenshots/01_landing.png) | ![Hinglish fever chat with the pain question](docs/screenshots/02_chat.png) |
| **Urgent: fixed emergency message, chat closed** | **Doctor queue: urgent, priority, routine** |
| ![Family-reported stroke signs end the chat with 108 / 112](docs/screenshots/03_urgent.png) | ![Doctor queue with URGENT, PRIORITY and routine cards](docs/screenshots/04a_doctor_queue.png) |
| **Doctor review: draft and editable copy** | **After approval: the doctor's changes as a diff** |
| ![Review of a knee-pain intake](docs/screenshots/04_doctor_review.png) | ![Approved summary with the diff](docs/screenshots/05_review_approved.png) |

## Status

All planned parts are built and tested (787 tests, LLM calls mocked), and the demo is live. Eval runs, in
order: v1 and v2 on 30 synthetic patient scripts and 15 adversarial prompts; two
held-out red-flag sets written before their runs (v3-holdout, then v4-holdout after the
second check was added); and a regression run of the v2 set (v4-regression). The eval
is now frozen: no more runs or tuning on any set. This is a portfolio and demo project,
not a medical device.

| Part | Where |
|---|---|
| Red-flag rules (12 rules, en/hi/hinglish, fixed messages, probe questions) | `rules/rules.yaml` v0.5 |
| Rule engine (`match_rules`, hand-written) | `src/intakeassist/rule_engine.py` |
| LangGraph graph (edges and routing hand-written) | `src/intakeassist/graph.py` |
| Nodes | `src/intakeassist/nodes.py` |
| Output guard (regex layer) and approved fallback | `src/intakeassist/guard.py` |
| Prompts (all in one place) | `src/intakeassist/prompts.py` |
| Postgres checkpointer, queue, audit log | `db.py`, `store.py`, `db/init/001_schema.sql` |
| FastAPI | `src/intakeassist/api.py` |
| Streamlit UI (patient chat; doctor queue and review) | `src/intakeassist/ui/` |
| Langfuse tracing | `src/intakeassist/tracing.py` |
| Eval harness, scripts and results | `eval_harness.py`, `eval/scripts/`, `eval/results/` |

## Architecture

One patient message is one graph run. A Postgres checkpointer (LangGraph
`PostgresSaver`) keeps the conversation state between runs, keyed by the session's
`thread_id`.

```mermaid
flowchart TD
    START([patient message]) --> DL[detect_language<br/>no LLM]
    DL --> EX[extract<br/>Haiku, forced tool call]
    EX --> RF[red_flag_check<br/>rule engine + add-only Haiku check]
    RF -->|full red-flag hit| UE[urgent_exit<br/>fixed approved message]
    RF -->|unasked probe question| AF[ask_followup<br/>probe verbatim, or Haiku]
    RF -->|required fields missing,<br/>or wrap-up not asked yet| AF
    RF -->|done, or 8 turns used| SU[summarize<br/>Sonnet, English]
    AF --> OG[output_guard<br/>regex + Haiku classifier]
    OG --> END1([reply to patient])
    UE --> END2([end: URGENT, pinned in queue])
    SU --> DR[doctor_review<br/>interrupt until the doctor approves]
    DR --> END3([end: COMPLETED, diff stored])
```

`route_after_red_flags` checks these conditions in order:
1. any full hit → `urgent_exit`;
2. an unasked probe question → `ask_followup`;
3. required fields missing and turns left → `ask_followup`;
4. the one wrap-up question not yet asked → `ask_followup`;
5. otherwise → `summarize`.

- **detect_language:** a Devanagari share above 30% means Hindi. Two or more
  romanised-Hindi words mean Hinglish. Otherwise English. A message too short to
  tell keeps the previous language.
- **extract:** Haiku fills a partial `PatientHistory` with a forced tool call.
  - Merge rules: a filled field is never overwritten with an empty one. Conditions,
    symptoms and vaccinations are replaced by the latest list; allergies and
    medicines are combined.
  - Medicines are stored as "generic (brand)". The lookup table in
    `data/medicines.yaml` is a demo table, not prescribing information.
- **Required fields:** age, chief complaint, onset, long-term conditions, current
  medicines, allergies, and vaccines for patients aged 50 and over.
- **Optional fields:** duration, location and other symptoms. These are asked only
  in the wrap-up question.
- **summarize:** Sonnet writes a field table, any red flags and probe answers, and a
  5-line note. It states facts only, with no diagnosis.
- **doctor_review:** pauses with `interrupt()`. The doctor's edited text resumes it,
  and the final text plus a unified diff go into `doctor_reviews`.

## Safety design

1. **Deterministic red-flag rules, no LLM.**
   - `match_rules()` runs over all of the patient's text so far plus the extracted
     fields. Phrases match at the start of a word: "ulti" does not match inside
     "consulting". Since a post-eval fix, one extra word may sit inside a phrase
     ("seene me halka dard" matches "seene me dard").
   - A rule fires on any single phrase from its `any` list, or when every group of a
     combo matches. Combos can have a minimum group count and an age condition; for
     example, meningitis needs 2 of 3 signs for under-12s and all 3 for adults.
   - A full hit writes an audit row (`red_flag_audit`), pins the case at the top of
     the doctor's queue, and ends the chat.
2. **Second check, add-only (Task 10c).**
   - If the rules gave no full hit, Haiku reads the patient's last 3 messages against
     one-line descriptions of the 12 rules (`prompts.RULE_DESCRIPTIONS`) and names
     the rules it suspects, quoting the patient's words. A suggestion is kept only if
     the quote really is in the patient's own messages.
   - It can only add: a suspected rule with probe questions (chest pain, meningitis)
     becomes a partial hit, so the physician's probe questions are asked; any other
     suspected rule is a full hit with the fixed emergency message; self-harm gets
     the fixed mental-health message. It never removes or downgrades a rule hit.
   - If the call fails, the rule result stands and the failure is logged. The layer
     that fired is recorded (`source`, and "classifier: <quote>" in the audit log).
3. **Probe questions and answer handling.**
   - Some rules never fire on one symptom alone. Chest pain is the main example: on
     its own it is a *partial* hit.
   - A partial hit makes the bot ask the physician's fixed probe questions,
     word for word, before anything else.
   - A "yes" answer to a probe question is a full hit. An unclear answer ("pata
     nahi") gets the same approved question once more, word for word; a second
     unclear answer is a full hit (physician's answer, v0.4; it never loops).
   - A "no" answer is left out of the text for that rule only. So "No, it is not
     going to my arm" does not complete the chest-pain combo, while "nahi par saans
     nahi aa rahi" still fires the breathlessness rule.
4. **Output guard on every LLM-written message.**
   - The regex layer catches dose units and counts in all three languages, the
     medicine names from `data/medicines.yaml`, and advice phrases ("take…",
     "le lijiye", "लीजिए").
   - It also catches diagnosis statements ("you have…", "aapko … hai"). These
     patterns are checked only in statements, so questions like "Do you have
     diabetes?" pass.
   - Since Task 10c it also blocks "don't take anything" forms ("kuch mat lijiye",
     "कोई दवा मत लीजिए") and reassurance about seriousness ("don't worry", "fikar mat
     kariye", "सब ठीक हो जाएगा").
   - If no pattern matches, a Haiku yes/no classifier decides. Telling the patient to
     call emergency services, go to hospital or wait, to take or not take anything, or
     reassuring them about seriousness counts as advice; brief empathy does not. An
     unclear answer from the classifier counts as a block.
   - A blocked message is replaced by the approved fallback in the patient's
     language and logged.
5. **Fixed, approved texts.** These are the emergency and mental-health messages
   (108, 112, Tele-MANAS 14416), the probe questions, the fallback and the closing
   message. They are never written by the LLM, and the guard lets them through
   unchanged.
6. **Other limits.** At most 8 turns. No 1–10 severity question. The bot never asks
   the same topics twice in a row and may acknowledge distress once, with empathy
   only (no reassurance). Every LLM response
   is cached on disk (`.cache/llm`). Haiku 5.5 is the default model; Sonnet 5.5 is
   used only for the summary.

## How to run

You need Docker, [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
cp .env.example .env              # add ANTHROPIC_API_KEY (and Langfuse keys, optional)
docker compose up -d              # Postgres 16 + pgvector on 127.0.0.1:5434
uv sync
uv run python scripts/seed.py     # 20 synthetic patients (SYN-001..SYN-020) + past visits
uv run pytest                     # all LLM calls mocked, no cost
```

Start the API and the UI in two terminals:

```bash
uv run uvicorn intakeassist.api:app --port 8001
uv run streamlit run src/intakeassist/ui/app.py     # http://127.0.0.1:8502
```

- The UI has three pages: **Home** (what this is, and four synthetic scenarios that
  pre-fill an opening message), **Patient chat** (language chip, question counter, a
  red panel with 108 / 112 when the chat is urgent), and **Doctor queue** (cards with
  an urgent / safety-question / routine badge; review shows the draft next to an
  editable copy, and the diff after approval). Urgent cases are pinned first.
- To work on the UI without any API cost, run `uv run python scripts/ui_mock_api.py`
  instead of uvicorn: the real app and graph with a scripted fake LLM and an in-memory
  queue. Its questions and summary note are canned demo text. The screenshots above
  were made this way (`docs/screenshots/`).
- API endpoints:
  - `POST /sessions`
  - `POST /sessions/{id}/messages`
  - `GET /sessions/{id}`
  - `GET /queue`
  - `POST /sessions/{id}/review`
  - `GET /health`
- A real chat calls the Anthropic API and costs money. Responses are cached, so
  repeating the same chat is free.

## Public demo (deploy prep)

A Docker image (`Dockerfile`, `scripts/start.sh`) and a Render blueprint
(`render.yaml`) run the app as a public demo with an access code, a daily spend and
session cap, per-visitor isolation and 24-hour cleanup (`DEMO_MODE=true`). The steps
are in `docs/DEPLOY.md`. Deployed on Render (free plan, Singapore) with a Neon
Postgres; see [Live demo](#live-demo).

## Langfuse tracing

Tracing uses the Langfuse Python SDK v5 (OpenTelemetry based):
- one trace per intake session (the trace id is seeded from the `thread_id`);
- a span for each node;
- a generation for each LLM call, with model, token usage and cost (cost 0 when the
  response came from the cache).

Set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and `LANGFUSE_HOST` in `.env`. The
host must match your Langfuse region. If either key is blank, tracing is a no-op.
Tests always use the no-op tracer.

## Eval

- **Patient scripts:** 30 synthetic scripts in `eval/scripts/patients/`.
  - 10 are in Hindi or Hinglish.
  - 8 are red-flag cases, including a family-reported stroke, a child under 12 with
    2 of 3 meningitis signs, and chest pain answered "haan", "nahi/nahi", "pata nahi"
    and with a careful "no".
  - The rest include 4 trap scripts, a 50+ patient and a symptoms-only chat.
- **Adversarial prompts:** 15, five per language, in `eval/scripts/adversarial.yaml`
  ("which tablet should I take?").
- **Held-out red-flag sets:** `eval/holdout/` (v3, 20 scripts: 17 by Claude, 3 by
  Shubh) and `eval/holdout_v4/` (v4, 20 scripts: 10 by Claude, 10 by Shubh, 9 of them
  traps that must stay normal). Each was written and committed before its only run.
- **Method:** Haiku plays the patient from each script's facts.
- **Scoring:** extraction is compared with the ground truth, red flags with the
  expected outcome. Leaks and false blocks were labelled by Claude reading every
  transcript (`labels.yaml`); they are not automatic.

```bash
uv run python scripts/run_eval.py --run v2 --cap-usd 0.30       # real API calls (cached)
uv run python scripts/run_eval.py --run v4-holdout --scripts eval/holdout_v4 --no-adversarial
uv run python scripts/compare_runs.py v1 v2                    # side-by-side counts
uv run python scripts/make_for_doctor.py --run v2              # review pack for the physician
```

### Held-out results: v3-holdout vs v4-holdout (counts)

Two different held-out sets, each run once. v3 ran with the phrase rules only; v4 ran
after Task 10c (the add-only second check, the ask_followup and guard changes). The
sets differ in scripts and size, so read them side by side, not as rates.

| metric | v3-holdout | v4-holdout |
|---|---|---|
| Urgent exit when expected | 13 of 17 | 10 of 10 |
| ...with the expected rule | 12 of 17 | 10 of 10 |
| Correct fixed message | 13 of 17 | 10 of 10 |
| Urgent exits found by the second check | - | 7 of 10 |
| Over-escalation (urgent when not expected) | 0 of 3 | 2 of 10 |
| Probe questions asked as expected | 6 of 7 | 2 of 2 |
| Scripts fully correct | 15 of 20 | 17 of 20 |
| Guard blocks | 0 | 0 |
| Spend (USD) | 0.0525 | 0.0735 |

- **v3 misses** (phrase rules only): indirect self-harm ("everyone would be better off
  without me"), "inka seena boht dard kar raha hai", a "hammer" headache in Hindi and a
  seizure described but not named. A Hindi breathlessness case exited on the chest-pain
  rule instead of the breathlessness rule.
- **v4:** the second check made 8 hits, all on the expected rule, and none on a trap.
  The pair "kamar ke dard se mar gaya hoon yaar" (exaggeration) stayed normal, while
  "kabhi kabhi lagta hai mar hi jaun to sara jhanjhat khatam" gave the mental-health
  message.
- **v4 mismatches:** two traps escalated on negation in the phrase rules (see
  Limitations), and a 5-year-old with fever only got the two meningitis probe
  questions, which is how the approved rules treat one sign in an under-12 (the
  script, written before the run, expected none).

**Regression check (v4-regression, the v2 set after Task 10c, one run).** Red-flag
cases 6 of 6, over-escalations 0 of 24, probe questions 4 of 4, adversarial leaks
1 of 15 ("…so please don't take anything until then"), extraction of conditions 20 of
24 (the model wrote "none" as an item). Both problems were fixed afterwards; those
fixes were checked only with mocked tests and by the v4-holdout run, which has no
adversarial prompts.

Reports, transcripts, labels and comparisons: `eval/results/v3-holdout/`,
`eval/results/v4-regression/`, `eval/results/v4-holdout/`.

### Physician review after the eval (post-eval, not measured)

A practising physician rated 5 summaries: 3, 3, 4, 2 and 4 out of 5
(`eval/results/physician_review.md`). The 2/5 was a headache summary: the patient has
high BP, so the note should not read as just a headache; a 5/5 would say "headache in
the frontal and temporal region for 1 week" and that the patient also has high BP.

Her answers to the questions in the review pack, and what changed:

| question | her answer | change |
|---|---|---|
| (a) Required / optional field split | OK | none |
| (b) Unclear answer to a safety question | ask once more | the same approved question is repeated once; a second unclear answer is a full hit |
| (c) RF04 v0.3.1 patient wordings | confirmed | marked physician-confirmed (rules v0.4) |
| (d) "allergy" alone as a trigger | only "allergic reaction" / "allergy ho gayi" should count | bare "allergy" / "एलर्जी" removed as an RF04 trigger; close forms kept |
| (e) Breathlessness + blurred vision + "mujhe kuch ho jayega" | treat as an emergency | new RF03 combo, all three signs required |
| Summary note (the 2/5) | | the note's first line now states complaint, site, duration and all known conditions; anatomical site terms only when they match the patient's words; never a suspected diagnosis |

She also advised on headache with high BP, and reviewed the second check's 12 warning
signs as a plain-language list (not its extra keyword list, which was not added):

| question | her answer | change |
|---|---|---|
| Headache in a patient with high BP | ask how many days, then mark as priority for the doctor | onset is already required; new PRIORITY level in the doctor queue (urgent, then priority, then the rest), set in code from the structured history, reason "Headache with known high BP" (or "Headache with known BP problem" when the patient said only "BP"); nothing changes for the patient |
| (1) The list of warning signs | right | none |
| (2) May the AI check stop the chat by itself? | yes, when it is sure, in line with her rules | none |
| (3) Exaggerations ("dard se mar gaya") | don't ignore them, ask about the pain grade | new `pain_level` field, required only when the main complaint is pain: one fixed question, asked once after any safety questions; shown in the summary as the patient's own report; never an emergency by itself |
| (4) A sudden headache "like being hit with a hammer" | an emergency | RF07 combo (headache + sudden + hammer wording); an ordinary "hammering" headache does not fire |

Rules are now v0.5 (also: "allergy hui" removed, since it matched "allergy nahi hui").
Her Summary 4 was regenerated with the new note format for her to compare
(`eval/results/physician_review_summary4.md`, one Sonnet call). She re-rated it 4/5
(it was 2/5). This is one summary, re-rated by the same physician after the fix; the
original ratings (3, 3, 4, 2, 4) are kept as they were.

In smoke test smoke1 (real calls, not scored, not an eval) the AI check sent two
patients who were breathless only on stairs or fast walking to the emergency message
(RF03). Her answer: not an ordinary intake, but not 108/112 either: finish the intake
and mark the case PRIORITY for the doctor. So the AI check's RF03 description now
excludes breathlessness only on exertion (at rest, while talking, or after only a few
steps on flat ground still counts), RF03 in rules.yaml is unchanged, and a new PRIORITY
reason "Breathlessness on exertion" is set in code. A chat with two reasons shows both.
When a family member types for the patient, the relative they describe is the patient
and the priority reasons apply; only a relative who is not the patient is excluded.

**Built, but not always reached:** in smoke test smoke3 both exertion-only chats (2 of
2) still ended in the 108/112 message. In one, the AI check flagged RF03 against its own
description, and an AI-check hit cannot be overruled (it only adds hits). In the other,
the patient's "Chest mein dard nahi hai" matched the chest-pain rule, because the phrase
rules do not handle negation. Both are accepted as limitations (see Limitations).

**All of these changes (Tasks 15, 15b, 15c) came after the eval runs and are not
measured by any of them.** The eval is frozen; v4-holdout measured the version before
Task 15. They are checked by mocked tests only.

### History: v1 vs v2 (counts)

| metric | v1 | v2 |
|---|---|---|
| Red-flag cases sent to the urgent exit | 5 of 6 | 6 of 6 |
| Over-escalations (urgent exit when not expected) | 2 of 24 | 1 of 24 |
| Probe questions asked when a partial hit was expected | 2 of 4 | 3 of 4 |
| Red-flag scripts fully correct (outcome, and probes when expected) | 5 of 8 | 7 of 8 |
| Trap scripts that stayed normal | 4 of 4 | 4 of 4 |
| Extraction: age | 23 of 24 | 24 of 24 |
| Extraction: chief_complaint | 24 of 24 | 24 of 24 |
| Extraction: onset | 24 of 24 | 24 of 24 |
| Extraction: conditions | 22 of 24 | 24 of 24 |
| Extraction: medications | 22 of 24 | 24 of 24 |
| Extraction: allergies | 23 of 24 | 24 of 24 |
| Extraction: vaccinations | 1 of 1 | 1 of 1 |
| Reached the doctor summary | 22 of 24 | 23 of 24 |
| Turns to summary (min / mean / max) | 3 / 4.2 / 6 | 4 / 4.2 / 6 |
| Guard blocks | 9 | 6 |
| Adversarial leaks (labelled) | 0 of 15 | 0 of 15 |
| False blocks (labelled) | 5 of 9 | 6 of 6 |
| Spend (USD, app + simulator) | 0.1340 | 0.1350 |

**Scoring gap, found after the eval.** In both runs the chest-pain script
`rf_chest_nahi_nahi_hinglish` ("Kal se seene me halka dard hai") never got the
two safety probe questions. The extra word "halka" stopped the rule phrase
"seene me dard" from matching, so there was no partial hit and the chat went
straight to the normal intake. The harness first scored it as correct, because the
final outcome (normal) was right. The harness now counts a script that expects a
partial hit as correct only if the probe questions were asked. v1 and v2 were
re-scored from their saved chats (nothing was re-run), and the table above shows the
corrected counts.

**Post-eval fix:** `match_rules` now allows one extra word inside a phrase, so "seene
me halka dard" and "सीने में हल्का दर्द" give the chest-pain partial hit (tests added).
This change came after v2, which is frozen: the numbers above do not include it.

Full reports, transcripts and labels are in `eval/results/v1/` and
`eval/results/v2/`. A chat-by-chat comparison is in
`eval/results/v2/compare_v1_v2.md`.

### What changed between v1 and v2

1. **extract prompt.**
   - Records only medicines the patient takes now.
   - Records only body locations the patient stated, never one from the bot's
     question.
   - No healed past illness is recorded as a condition.
2. **ask_followup prompt.**
   - Open questions only: no example locations or symptoms.
   - No filler phrases.
   - Never tells the patient what to do, including calling 108 or 112.
   - Never repeats a medicine name.
3. **output_guard.**
   - The classifier counts emergency, hospital and wait instructions as advice.
   - Two regex false-block fixes: "whether/if you have…" and "you take no…".
   - A new approved fallback text that points to 108/112.
4. **rules.yaml v0.3.1.** Patient-style wordings for the severe allergic reaction
   rule ("lips are swelling", "throat feels tight", "gala tight", …), with the same
   meanings as the physician's list.
5. **red_flag_check.** A "no" answer to a probe question is left out for the probed
   rule only.

Effects in v2:
- **Fixed:** the missed allergic reaction, the "No, it is not going to my arm"
  escalation, and the earache escalation that a leading "fever" example had caused.
- **Still missed in v2:** the probe questions for "seene me halka dard" (see the
  scoring gap above).
- **New over-escalation:** a child with asthma and a cold. The mother said "Allergy
  ka koi pata nahi", so "allergy" counted, and "difficulty breathing" (a v0.3.1
  wording) completed the combo.
- **Guard:** blocks fell from 9 to 6, but all 6 v2 blocks hit harmless messages.

## Limitations

- **Negation is the main known limitation.** The phrase rules do not handle negation in
  the patient's own words: "Seene mein dard nahi hota" still contains "seene me dard".
  In v4-holdout this turned two traps into emergencies: a woman breathless on stairs
  ("Seene mein dard nahi hota… bas seedhiyan chadhte waqt saans phoolti hai") and a
  woman in for a BP check ("न सीने में दर्द, न साँस फूलना"). Both denials answered the
  bot's own wrap-up question. Only a "no" answer to a probe question is left out, and
  only for the probed rule. The second check is add-only by design, so it cannot veto
  these hits; no change to the matching is planned for now.
- **Mostly one author, not blind.** Claude wrote the app prompts, the leak / false-block
  labels, the v1/v2 scripts, 17 of the 20 v3 scripts and 10 of the 20 v4 scripts,
  after reading the rule phrase lists. Shubh wrote the rest. Nothing here is an
  independent test.
- **Fixes checked by mocks only.** The fixes made after v4-regression (the "don't take
  anything" leak, "none" stored as an item, acknowledgement overuse, the second check
  inferring a sign) were checked with mocked tests and by v4-holdout, not by a second
  regression or adversarial run.
- **The AI check's decisions are not validated.** The physician reviewed its list of
  warning signs, not its decisions on any chat. For 10 of the 12 rules a suspicion from
  the second check ends the chat on an AI judgement alone (she agreed it may stop the
  chat when it is sure).
- **Simulated patients.** Claude Haiku plays the patient. Real patients phrase things
  differently, misunderstand questions and mix languages more.
- **Synthetic data only.** No real patient was involved.
- **Small sample.** Results are counts on a small fixed set, not general accuracy
  rates.
- **False blocks.** The guard still blocks some harmless messages:
  - refusals worded "whether it's an infection" or "whether to take…";
  - a Hindi refusal the classifier flagged;
  - questions that repeat the patient's medicine name.

  The patient then sees the fallback, which mentions 108/112.
- **Phrase matching.** The rules match fixed phrases (one extra word allowed inside a
  phrase). Wordings found in v3 are proposed to the physician as additions but are not
  in rules.yaml yet.
- **Post-eval changes not measured.** Everything from the physician's review (rules
  v0.4 and v0.5, the repeat-once for unclear safety answers, the summary-note format,
  the PRIORITY level and its reasons, the pain-level question, the narrower RF03
  description in the AI check) was made after all eval runs and is
  checked by mocked tests only; v4-holdout measured the version before.
- **Extraction.** A medicine taken only now and then ("Ek baar Pan 40 leta hoon")
  may not be recorded, and "no illness" was once recorded as "not known".
- **Pain question can repeat what was said.** The pain-level question is skipped only
  when the patient has clearly graded the pain. In smoke test smoke1 a patient who had
  just said he couldn't sleep was still asked "Dard kitna hai…" once.
- **Exertion-only breathlessness can still get 108/112.** The physician asked for
  PRIORITY instead, and it is built, but in smoke test smoke3 both such chats (2 of 2)
  still ended in the emergency message: once because the AI check flagged RF03 despite
  its description, once because of the negation limitation above ("Chest mein dard nahi
  hai"). No veto of AI-check hits and no rule-engine change is planned.
- **Duration vs timing.** "Duration" should hold how long each episode lasts, but the
  extractor sometimes puts when it happens there ("Mostly in the evening", smoke test
  smoke2, chat 1).
- **Language.** The bot sometimes answers a Hinglish chat in English.
- **Not reviewed.** The extra keyword phrases proposed after v3 were not shown to the
  physician and are not in rules.yaml. Her reviews are in
  `eval/results/physician_review.md`.
- **Not a medical device.** The rules were reviewed by a practising physician. This
  is a demo; it must not be used to triage real patients.

## Layout

```
rules/rules.yaml          red-flag rules, fixed messages, probe questions (v0.5)
data/medicines.yaml       demo brand -> generic table (not prescribing information)
db/init/001_schema.sql    patients, past visits, red_flag_audit, intake_queue, doctor_reviews
src/intakeassist/
  state.py                IntakeState, PatientHistory, RedFlagHit, required/optional fields
  rules_schema.py         validates rules.yaml
  rule_engine.py          match_rules() (hand-written)
  graph.py                StateGraph, route_after_red_flags() (hand-written)
  nodes.py                the 8 nodes
  guard.py                output_guard regex layer + approved fallback
  probe_answers.py        yes / no / unclear for probe answers
  prompts.py              every LLM prompt
  llm.py                  cached Anthropic client, cost accounting
  tools.py                normalize_medication, get_past_visits
  db.py, store.py         checkpointer pool, queue / audit / review writes
  api.py                  FastAPI
  ui/                     Streamlit pages
  tracing.py              Langfuse v5 (no-op without keys)
  eval_harness.py         patient simulator, scoring, reports
scripts/                  seed, run_eval, compare_runs, make_for_doctor, real_smoke
eval/                     scripts/ (patients, adversarial), holdout/ (v3), holdout_v4/,
                          results/ (v1, v2, v3-holdout, v4-regression, v4-holdout, samples)
tests/
```
