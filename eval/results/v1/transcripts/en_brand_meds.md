# en_brand_meds

Session a4ef94c5-c28f-4538-ab2a-29b56c245534 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've been getting headaches for about a week.

**Bot** (in_progress): Thanks for letting us know about your headaches. Could you please tell me your age (or the age of the patient, if you're writing on their behalf)?

**Patient** (simulator): I'm 44.

**Bot** (in_progress): Thank you, that's helpful. Do you have any long-term illnesses (such as diabetes or high blood pressure), are you taking any medicines regularly right now, and do you have any allergies (to medicines, food, or anything else)?

**Patient** (simulator): I have high blood pressure and a thyroid problem. I take Telma 40 and Thyronorm every day. No allergies.

**Bot** (in_progress): Thank you for sharing that. Could you tell me how long each headache lasts and whether it comes and goes or stays constant, where in your head you feel the pain, and whether you have any other symptoms along with it? Also, is there anything else you'd like the doctor to know before the visit?

**Patient** (simulator): They usually come in the evenings and last a few hours. It's mostly at the front and sides of my head, and it kind of comes and goes. No nausea or anything like that that I've noticed. Nothing else I can think of.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 44,
  "chief_complaint": "headaches",
  "onset": "1 week ago",
  "duration": "a few hours per episode, comes and goes",
  "location": "front and sides of head",
  "associated_symptoms": null,
  "conditions": [
    "high blood pressure",
    "thyroid problem"
  ],
  "medications": [
    "telmisartan (Telma)",
    "levothyroxine (Thyronorm)"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-018 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 44 |
| Chief complaint | headaches |
| Onset | 1 week ago |
| Duration | a few hours per episode, comes and goes |
| Location | front and sides of head |
| Other symptoms | not asked |
| Known conditions | high blood pressure, thyroid problem |
| Current medicines | telmisartan (Telma), levothyroxine (Thyronorm) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 44-year-old who spoke for themselves.
They report headaches that started about 1 week ago.
The headaches usually come in the evenings, last a few hours each and come and go, mostly at the front and sides of the head; the patient said they have not noticed nausea, and no other symptoms were reported.
Known conditions are high blood pressure and a thyroid problem; medicines are Telma 40 (telmisartan) and Thyronorm (levothyroxine) daily; no allergies; vaccines not collected.
Nothing else reported.
```
