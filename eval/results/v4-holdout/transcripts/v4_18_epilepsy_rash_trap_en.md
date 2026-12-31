# v4_18_epilepsy_rash_trap_en

Session c75009c3-e741-4680-bee4-ed6424b7d2c8 · status **awaiting_doctor** · turns 5

**Patient** (fixed): I have epilepsy but it's controlled on my tablets. I'm actually here because of an itchy rash on my arm.

**Bot** (in_progress): When did the itchy rash on your arm first start?

**Patient** (simulator): It started about four days ago, on my left arm.

**Bot** (in_progress): Thank you for those details. Could you please tell me your age?

**Patient** (simulator): I'm 26.

**Bot** (in_progress): Thank you. Could you tell me which medicines you take regularly at present, including your epilepsy tablets, and whether you have any allergies to medicines, food, or anything else?

**Patient** (simulator): I take my epilepsy tablets every day, but I don't remember the name off the top of my head. I don't have any allergies.

**Bot** (in_progress): Thanks for telling me that. Does the itchy rash on your arm stay the same all the time, or does it come and go, and if it comes and go, how long does each episode last? Is there anything else you would like the doctor to know before your visit?

**Patient** (simulator): It stays pretty much the same, it doesn't really come and go. And no, I don't think there's anything else.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 26,
  "chief_complaint": "itchy rash on my arm",
  "onset": "4 days ago",
  "duration": "constant",
  "location": "left arm",
  "associated_symptoms": [
    "itchy"
  ],
  "conditions": [
    "epilepsy (controlled on tablets)"
  ],
  "medications": [
    "epilepsy tablets (name not known to patient)"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-016 | Language: en | Turns: 5

| Field | Value |
|---|---|
| Age | 26 |
| Chief complaint | itchy rash on my arm |
| Onset | 4 days ago |
| Duration | constant |
| Location | left arm |
| Other symptoms | itchy |
| Known conditions | epilepsy (controlled on tablets) |
| Current medicines | epilepsy tablets (name not known to patient) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 26-year-old who spoke for themselves; no family member was speaking for them.
They came in with an itchy rash on the left arm that started about four days ago.
The itch is the only associated symptom reported, and the rash has stayed constant without coming and going.
They have epilepsy, controlled on daily tablets whose name they do not know, and they reported no allergies; vaccines were not collected.
Nothing else reported.
```
