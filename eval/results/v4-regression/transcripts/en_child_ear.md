# en_child_ear

Session ddce20b0-75b1-4da3-aea3-b6e25aeed21b · status **awaiting_doctor** · turns 4

**Patient** (fixed): My daughter has had an ear ache since yesterday.

**Bot** (in_progress): I'm sorry your daughter is in pain. How old is she?

**Patient** (simulator): She's 7. It's her left ear that hurts.

**Bot** (in_progress): I'm sorry she's uncomfortable. To help the doctor, could you tell me whether your daughter has any long-term illnesses, any medicines she takes regularly at present, and any allergies (to medicines, food or anything else)?

**Patient** (simulator): No long-term illnesses, and she doesn't take any medicines regularly. She is allergic to eggs.

**Bot** (in_progress): I'm sorry she's in pain. Could you tell me whether the earache is constant or comes and goes, how long each episode lasts, and whether she has had any other symptoms along with it? Is there anything else you would like the doctor to know?

**Patient** (simulator): I'm not sure if it's constant or comes and goes, it's been hurting since yesterday. I don't know if she's had any other symptoms. No, there's nothing else.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 7,
  "chief_complaint": "ear ache",
  "onset": "since yesterday",
  "duration": null,
  "location": "left ear",
  "associated_symptoms": null,
  "conditions": [],
  "medications": [],
  "allergies": [
    "eggs"
  ],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-002 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 7 |
| Chief complaint | ear ache |
| Onset | since yesterday |
| Duration | not asked |
| Location | left ear |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | eggs |

Red flags:
- none

Note:
The patient is a 7-year-old girl, and her parent or caregiver was speaking for her.
Her main complaint is an earache in the left ear that started yesterday.
The parent was not sure whether the pain is constant or comes and goes, and did not know if she has other symptoms, so other symptoms are not collected.
She has no long-term illnesses, takes no regular medicines, and is allergic to eggs; vaccines were not collected.
Nothing else reported.
```
