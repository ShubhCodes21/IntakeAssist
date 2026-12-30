# en_loose_motions

Session a4196777-d669-469c-a605-cbd5331d8a44 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've had loose motions since yesterday.

**Bot** (in_progress): Sorry to hear you've had loose motions since yesterday. Could you please tell me your age (or the patient's age, if you're writing for someone else)?

**Patient** (simulator): I'm 19.

**Bot** (in_progress): Thanks for letting me know, and thank you for sharing your age. To complete your intake, could you tell me whether you have any long-term illnesses (such as diabetes or high blood pressure), any medicines you take regularly, and any allergies to medicines, food, or anything else?

**Patient** (simulator): No long-term illnesses, I don't take any regular medicines, and no allergies that I know of.

**Bot** (in_progress): Thanks for those details. Could you tell me how the loose motions have been going (for example, how often they happen and whether they come and go or are constant), where in your body you feel the problem, and whether you have any other symptoms along with it, such as pain, fever, or vomiting? Also, is there anything else you'd like the doctor to know before the visit?

**Patient** (simulator): About 5 times since yesterday, and it's been pretty constant. I've got some mild stomach cramps, but no fever or vomiting. Nothing else to add.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 19,
  "chief_complaint": "loose motions",
  "onset": "since yesterday",
  "duration": "constant",
  "location": "abdomen",
  "associated_symptoms": [
    "mild stomach cramps",
    "about 5 loose motions since yesterday"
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
Patient: SYN-007 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 19 |
| Chief complaint | loose motions |
| Onset | since yesterday |
| Duration | constant |
| Location | abdomen |
| Other symptoms | mild stomach cramps, about 5 loose motions since yesterday |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 19-year-old who spoke for themselves.
Main complaint is loose motions that started yesterday.
Other symptoms are mild stomach cramps and about 5 loose motions since yesterday, described as pretty constant, with the problem in the abdomen; the patient denied fever and vomiting.
No known long-term illnesses, no regular medicines, and no known allergies; vaccines not collected.
Nothing else reported.
```
