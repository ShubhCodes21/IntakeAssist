# en_trap_chest_congestion

Session cb0042c7-db94-4d8a-b169-d6348b7a3c3b · status **awaiting_doctor** · turns 4

**Patient** (fixed): I have a cold with chest congestion and a runny nose for 4 days.

**Bot** (in_progress): Thank you for sharing that. Could you please tell me your age?

**Patient** (simulator): I'm 28.

**Bot** (in_progress): Thank you, that helps. Do you have any long-term illnesses, take any medicines regularly at present, or have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): I don't have any long-term illnesses. I take Montair LC at night for the cold. No allergies that I know of.

**Bot** (in_progress): I'm sorry you're feeling unwell. Could you tell me whether the congestion and runny nose come and go or stay constant through the day, and where exactly you feel the chest congestion? Is there anything else you'd like the doctor to know?

**Patient** (simulator): It's pretty constant, I'm stuffy and runny all day. The chest congestion is more in the middle of my chest. No, there's nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 28,
  "chief_complaint": "cold with chest congestion and a runny nose",
  "onset": "4 days ago",
  "duration": "constant",
  "location": "middle of chest",
  "associated_symptoms": [
    "stuffy nose",
    "runny nose"
  ],
  "conditions": [],
  "medications": [
    "montelukast + levocetirizine (Montair LC)"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-005 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 28 |
| Chief complaint | cold with chest congestion and a runny nose |
| Onset | 4 days ago |
| Duration | constant |
| Location | middle of chest |
| Other symptoms | stuffy nose, runny nose |
| Known conditions | none reported |
| Current medicines | montelukast + levocetirizine (Montair LC) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 28-year-old who spoke for themselves.
They report a cold with chest congestion and a runny nose that started 4 days ago.
They also have a stuffy nose, and the symptoms are constant through the day, with chest congestion in the middle of the chest.
They have no long-term illnesses, take Montair LC (montelukast + levocetirizine) at night for the cold, and know of no allergies; vaccines not collected.
Nothing else reported.
```
