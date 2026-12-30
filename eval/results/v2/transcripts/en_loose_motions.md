# en_loose_motions

Session 98ddd884-a912-46b3-8e1a-b520c253e0b3 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've had loose motions since yesterday.

**Bot** (in_progress): Sorry to hear you've had loose motions since yesterday. Could you please tell me your age?

**Patient** (simulator): I'm 19.

**Bot** (in_progress): Thank you for telling me your age. Could you please share whether you have any long-term illnesses, the medicines you take regularly at present, and any allergies you know of (to medicines, food, or anything else)?

**Patient** (simulator): No long-term illnesses, I don't take any regular medicines, and no allergies that I know of.

**Bot** (in_progress): Thank you for that. Could you tell me how the loose motions have been going, such as how often they happen and whether they come and go or stay constant, and where in your body you feel the problem? Please also let us know about any other symptoms you have along with it, and anything else you'd like the doctor to know.

**Patient** (simulator): About 5 times since yesterday. I get mild stomach cramps, mostly around my belly button. Nothing else that I've noticed.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 19,
  "chief_complaint": "I've had loose motions since yesterday.",
  "onset": "since yesterday",
  "duration": null,
  "location": "around the belly button",
  "associated_symptoms": [
    "about 5 loose motions since yesterday",
    "mild stomach cramps"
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
| Chief complaint | I've had loose motions since yesterday. |
| Onset | since yesterday |
| Duration | not asked |
| Location | around the belly button |
| Other symptoms | about 5 loose motions since yesterday, mild stomach cramps |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 19-year-old who spoke for themselves.
Main complaint is loose motions since yesterday.
Also reports about 5 loose motions since yesterday and mild stomach cramps mostly around the belly button.
No long-term illnesses, no regular medicines, and no known allergies; vaccines not collected.
Nothing else reported.
```
