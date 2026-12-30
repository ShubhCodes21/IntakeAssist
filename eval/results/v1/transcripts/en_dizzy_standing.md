# en_dizzy_standing

Session 54f034dc-4325-4901-b55b-32d8d35dd7d9 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I feel dizzy when I stand up, for the last 3 days.

**Bot** (in_progress): Thank you for letting us know about the dizziness. Could you please tell us your age, or the age of the person we are helping if you are writing for someone else?

**Patient** (simulator): I'm 33.

**Bot** (in_progress): Thank you, that's helpful. Could you please tell us whether you have any long-term illnesses (such as diabetes or high blood pressure), any medicines you take regularly at present, and whether you have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): No long-term illnesses that I know of, I don't take any medicines regularly, and no allergies.

**Bot** (in_progress): Thank you for that information. Could you tell us how long each episode of dizziness lasts, or whether it is constant, and whether there is anything else you would like the doctor to know before your visit?

**Patient** (simulator): It comes and goes, maybe a minute or two each time, and it's only when I stand up fast. Nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 33,
  "chief_complaint": "I feel dizzy when I stand up",
  "onset": "3 days ago",
  "duration": "1-2 minutes per episode, comes and goes",
  "location": "not localised",
  "associated_symptoms": [
    "dizziness on standing"
  ],
  "conditions": [],
  "medications": [],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: unknown | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 33 |
| Chief complaint | I feel dizzy when I stand up |
| Onset | 3 days ago |
| Duration | 1-2 minutes per episode, comes and goes |
| Location | not localised |
| Other symptoms | dizziness on standing |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 33-year-old who spoke for themselves.
They report feeling dizzy when they stand up, which started 3 days ago.
Each episode lasts about 1-2 minutes, comes and goes, and happens only when standing up fast; no other symptoms were reported and no location applies.
They have no known long-term illnesses, take no regular medicines and have no allergies; vaccines were not collected.
Nothing else reported.
```
