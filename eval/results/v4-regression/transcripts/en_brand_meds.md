# en_brand_meds

Session c741b087-9404-4900-a8ac-597c67e8d72e · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've been getting headaches for about a week.

**Bot** (in_progress): I'm sorry you've been dealing with headaches for a week. Could you tell me your age?

**Patient** (simulator): I'm 44.

**Bot** (in_progress): Thank you for telling me your age. Could you please share any long-term illnesses you already have, the regular medicines you take at present, and any allergies you have, including to medicines, food or anything else?

**Patient** (simulator): I have high blood pressure and a thyroid problem. I take Telma 40 and Thyronorm every day. No allergies.

**Bot** (in_progress): Thank you for sharing that. Could you tell me how long each headache lasts, whether it comes and goes or stays constant, where you feel the pain, and whether you have any other symptoms along with it? Also, is there anything else you would like the doctor to know?

**Patient** (simulator): They usually start in the evening and last a few hours. It comes and goes. The pain is mostly at the front and sides of my head. I don't have anything else with it, no nausea or vision problems. No, nothing else for the doctor.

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
    "telmisartan (Telma 40)",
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
| Current medicines | telmisartan (Telma 40), levothyroxine (Thyronorm) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 44-year-old who spoke for themselves.
Main complaint is headaches that started about 1 week ago.
Each headache usually starts in the evening and lasts a few hours, comes and goes, and is mostly at the front and sides of the head; the patient denied nausea and vision problems and reported no other symptoms.
Known conditions are high blood pressure and a thyroid problem; takes Telma 40 (telmisartan) and Thyronorm (levothyroxine) daily; no allergies; vaccines not collected.
Nothing else reported.
```
