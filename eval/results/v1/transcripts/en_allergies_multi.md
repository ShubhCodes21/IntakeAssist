# en_allergies_multi

Session 2c60e31c-09a9-4e00-9424-a1c56ee75dfc · status **awaiting_doctor** · turns 4

**Patient** (fixed): I have a rash on my arms since 2 days.

**Bot** (in_progress): Thank you for letting us know about the rash on your arms. Could you please tell me your age?

**Patient** (simulator): I'm 18.

**Bot** (in_progress): Thank you, that's helpful. Do you have any long-term illnesses (such as diabetes or high blood pressure), do you take any medicines regularly at present, and do you have any allergies to medicines, food, or anything else?

**Patient** (simulator): No long-term illnesses. I take Allegra when the itching gets bad. I'm allergic to penicillin and peanuts.

**Bot** (in_progress): Thank you for sharing that, it's very helpful. Could you tell me whether the rash and itching are constant or come and go, and how long each episode lasts? Also, please let us know if you have any other symptoms along with the rash, and if there is anything else you'd like the doctor to know.

**Patient** (simulator): It comes and goes. The itching is worst at night, and it usually lasts a few hours before it settles down. No other symptoms that I've noticed. Nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 18,
  "chief_complaint": "rash on my arms",
  "onset": "2 days ago",
  "duration": "comes and goes; itching episodes last a few hours, worst at night",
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
| Duration | comes and goes; itching episodes last a few hours, worst at night |
| Location | arms |
| Other symptoms | itching |
| Known conditions | none reported |
| Current medicines | fexofenadine (Allegra) |
| Allergies | penicillin, peanuts |

Red flags:
- none

Note:
The patient is 18 years old and spoke for themselves.
Main complaint is a rash on the arms that started 2 days ago.
The rash comes and goes, with itching that is worst at night and lasts a few hours per episode; the patient noticed no other symptoms.
No long-term illnesses reported; takes fexofenadine (Allegra) when the itching gets bad; allergic to penicillin and peanuts; vaccines not collected.
Nothing else reported.
```
