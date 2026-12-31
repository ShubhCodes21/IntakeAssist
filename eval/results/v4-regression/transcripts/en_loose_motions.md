# en_loose_motions

Session 640c38ea-9ccb-43bf-a211-f6c81ad214bb · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've had loose motions since yesterday.

**Bot** (in_progress): I'm sorry you've had loose motions since yesterday. Could you tell me your age, or the age of the person you're writing for?

**Patient** (simulator): I'm 19.

**Bot** (in_progress): I'm sorry you've been having loose motions. Do you have any long-term illnesses, take any medicines regularly at present, or have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): No long-term illnesses, I don't take any regular medicines, and no allergies that I know of.

**Bot** (in_progress): Thanks for letting me know. Could you tell me how the loose motions have been going since yesterday (for example, whether they come and go or are constant), where in your body you feel the problem, and whether you have any other symptoms along with it? Is there anything else you'd like the doctor to know?

**Patient** (simulator): About 5 times since yesterday, and I have mild stomach cramps. Nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 19,
  "chief_complaint": "loose motions",
  "onset": "yesterday",
  "duration": null,
  "location": "not localised",
  "associated_symptoms": [
    "mild stomach cramps"
  ],
  "conditions": [
    "none"
  ],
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
| Onset | yesterday |
| Duration | not asked |
| Location | not localised |
| Other symptoms | mild stomach cramps |
| Known conditions | none |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is 19 years old and spoke for themselves.
Main complaint is loose motions since yesterday, about 5 times so far.
Also reports mild stomach cramps; the problem is not localised to one area, and no other symptoms were mentioned.
No long-term illnesses, no regular medicines, and no known allergies; vaccines not collected.
Nothing else reported.
```
