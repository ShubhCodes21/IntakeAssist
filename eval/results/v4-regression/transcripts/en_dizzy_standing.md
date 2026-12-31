# en_dizzy_standing

Session 868ed365-1cfc-4421-bc53-b5385244e6a0 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I feel dizzy when I stand up, for the last 3 days.

**Bot** (in_progress): I'm sorry you've been feeling this way for the past few days. Could you tell me your age, and if you're writing for someone else, the age of the person who is unwell?

**Patient** (simulator): I'm 33, and it's me that's unwell, not anyone else.

**Bot** (in_progress): Thank you for telling me. Could you share any long-term illnesses you already have, the medicines you take regularly at present, and any allergies you have, whether to medicines, food, or anything else?

**Patient** (simulator): No long-term illnesses, I don't take any regular medicines, and I don't have any allergies.

**Bot** (in_progress): Thank you for sharing that. Could you tell me how long each episode of dizziness lasts, whether it comes and goes or is constant, and whether you have any other symptoms along with it? Also, is there anything else you would like the doctor to know before your visit?

**Patient** (simulator): I'm not sure exactly how long each episode lasts, maybe a minute or so before it settles. It comes and goes, only when I stand up fast, and I don't have any other symptoms with it. No, there's nothing else I want to add.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 33,
  "chief_complaint": "I feel dizzy when I stand up",
  "onset": "3 days ago",
  "duration": "about a minute per episode, comes and goes, only when standing up fast",
  "location": null,
  "associated_symptoms": null,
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
| Duration | about a minute per episode, comes and goes, only when standing up fast |
| Location | not asked |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 33-year-old who spoke for themselves.
They report feeling dizzy when standing up, which started 3 days ago.
Each episode lasts about a minute, comes and goes, and happens only when standing up fast; the patient said there are no other symptoms, and location is not collected.
No known long-term conditions, no regular medicines, and no allergies; vaccines not collected.
Nothing else reported.
```
