# en_allergies_multi

Session 9484ddbb-68da-4123-8e44-6d26f03e555e · status **awaiting_doctor** · turns 4

**Patient** (fixed): I have a rash on my arms since 2 days.

**Bot** (in_progress): I'm sorry you're dealing with this rash. Could you please tell me your age?

**Patient** (simulator): I'm 18.

**Bot** (in_progress): Thank you for letting me know you're 18. Do you have any long-term illnesses, take any medicines regularly at present, or have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): I don't have any long-term illnesses. I'm allergic to penicillin and peanuts. I take Allegra when the itching gets bad.

**Bot** (in_progress): Thank you for sharing your allergies and medicine details. Could you tell me whether the rash on your arms is constant or comes and goes, and if it comes and goes, how long each episode usually lasts? Is there anything else you would like the doctor to know before the visit?

**Patient** (simulator): It comes and goes. Each time it lasts a few hours and then fades, and then it comes back.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 18,
  "chief_complaint": "rash on my arms",
  "onset": "2 days ago",
  "duration": "a few hours per episode, comes and goes",
  "location": "arms",
  "associated_symptoms": [
    "itching"
  ],
  "conditions": [],
  "medications": [
    "fexofenadine (Allegra)"
  ],
  "allergies": [
    "penicillin",
    "peanuts"
  ],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-013 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 18 |
| Chief complaint | rash on my arms |
| Onset | 2 days ago |
| Duration | a few hours per episode, comes and goes |
| Location | arms |
| Other symptoms | itching |
| Known conditions | none reported |
| Current medicines | fexofenadine (Allegra) |
| Allergies | penicillin, peanuts |

Red flags:
- none

Note:
The patient is 18 years old and was speaking for themselves.
They report a rash on their arms that started 2 days ago.
They also report itching, and the rash comes and goes, with each episode lasting a few hours before fading.
They have no long-term illnesses, take Allegra (fexofenadine) when the itching is bad, and are allergic to penicillin and peanuts; vaccines were not collected.
Nothing else reported.
```
