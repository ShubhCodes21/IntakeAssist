# en_allergies_multi

Session fd1de6f4-5a5e-48c5-925d-84cba390fe1d · status **awaiting_doctor** · turns 4

**Patient** (fixed): I have a rash on my arms since 2 days.

**Bot** (in_progress): Thank you for letting us know about the rash on your arms. Could you please tell me your age?

**Patient** (simulator): I'm 18.

**Bot** (in_progress): Thank you for sharing your age. Could you tell me about any long-term illnesses you have, any medicines you take regularly, and whether you have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): I don't have any long-term illnesses. I'm allergic to penicillin and peanuts. I take Allegra when the itching gets bad.

**Bot** (in_progress): Thank you for sharing that. Could you tell me whether the rash is constant or comes and goes, and how long each episode lasts? Also, have you noticed any other symptoms along with the rash, and is there anything else you would like the doctor to know?

**Patient** (simulator): It comes and goes, mostly itchy when it flares up. I don't really know how long each flare lasts, maybe an hour or a few hours. I haven't noticed any other symptoms. Nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 18,
  "chief_complaint": "rash on my arms",
  "onset": "2 days ago",
  "duration": "an hour or a few hours per flare",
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
| Duration | an hour or a few hours per flare |
| Location | arms |
| Other symptoms | itching |
| Known conditions | none reported |
| Current medicines | fexofenadine (Allegra) |
| Allergies | penicillin, peanuts |

Red flags:
- none

Note:
The patient is an 18-year-old who spoke for themselves.
They report a rash on both arms that started 2 days ago.
The rash comes and goes with itching during flares, each lasting about an hour or a few hours, and they have not noticed other symptoms.
They report no long-term illnesses, take fexofenadine (Allegra) when the itching gets bad, and are allergic to penicillin and peanuts; vaccines not collected.
Nothing else reported.
```
