# en_child_ear

Session 2def1e72-2121-4a32-9c60-1b60d928cf3a · status **awaiting_doctor** · turns 4

**Patient** (fixed): My daughter has had an ear ache since yesterday.

**Bot** (in_progress): Thank you for letting us know. How old is your daughter?

**Patient** (simulator): She's 7 years old.

**Bot** (in_progress): Thank you for the details. To help the doctor, could you tell me whether your daughter has any long-term illnesses, takes any medicines regularly at present, or has any allergies (to medicines, food, or anything else)?

**Patient** (simulator): She doesn't have any long-term illnesses and doesn't take any medicines regularly. She is allergic to eggs.

**Bot** (in_progress): Thank you for the information about your daughter's health and allergy. Could you tell me whether the earache is constant or comes and goes, which ear or ears it affects, and whether she has any other symptoms along with it? Is there anything else you would like the doctor to know?

**Patient** (simulator): It's in her left ear, and it's been constant since yesterday. I don't know of any other symptoms. No, there's nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 7,
  "chief_complaint": "ear ache",
  "onset": "since yesterday",
  "duration": "constant",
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
| Duration | constant |
| Location | left ear |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | eggs |

Red flags:
- none

Note:
The patient is a 7-year-old girl, and her parent spoke for her in the chat.
She has had an ear ache since yesterday.
The pain is in the left ear and has been constant; the parent knows of no other symptoms, and none were specifically denied.
She has no long-term illnesses, takes no regular medicines, and is allergic to eggs; vaccines were not collected.
Nothing else reported.
```
