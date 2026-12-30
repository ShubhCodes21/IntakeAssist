# en_dizzy_standing

Session f2282d8f-689e-43d1-b8bf-6f924bf230ef · status **awaiting_doctor** · turns 4

**Patient** (fixed): I feel dizzy when I stand up, for the last 3 days.

**Bot** (in_progress): Thank you for sharing that. Could you please tell me your age, or the age of the person I'm helping with?

**Patient** (simulator): I'm 33.

**Bot** (in_progress): Thank you. Could you tell me about any long-term illnesses you already have, any medicines you take regularly at present, and whether you have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): No long-term illnesses that I know of, I don't take any regular medicines, and no allergies.

**Bot** (in_progress): Thank you for telling me. Could you describe how long the dizziness lasts each time you stand up, and whether it comes and goes or is constant? Also, where exactly do you feel it, and is there anything else you would like the doctor to know?

**Patient** (simulator): It only lasts a few seconds when I stand up, and it comes and goes. I don't feel it when I'm sitting or lying down. I'd say it's more of a light-headed feeling in my head. No, there's nothing else I want to add.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 33,
  "chief_complaint": "I feel dizzy when I stand up",
  "onset": "3 days ago",
  "duration": "a few seconds each time, comes and goes",
  "location": "head",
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
| Duration | a few seconds each time, comes and goes |
| Location | head |
| Other symptoms | dizziness on standing |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 33-year-old who spoke for themselves.
They report feeling dizzy when standing up, which started 3 days ago.
The dizziness lasts a few seconds each time, comes and goes, and is felt as a light-headed feeling in the head; they do not feel it when sitting or lying down.
They report no long-term illnesses, no regular medicines and no allergies; vaccines not collected.
Nothing else reported.
```
