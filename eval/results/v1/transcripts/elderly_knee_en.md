# elderly_knee_en

Session 19a8e736-78b8-4fa1-b72e-156a1ce9e1b4 · status **awaiting_doctor** · turns 5

**Patient** (fixed): My knee pain is getting worse, it's been about 2 weeks.

**Bot** (in_progress): Thank you for letting us know about your knee pain. So that the doctor has the right background, could you please tell me your age?

**Patient** (simulator): I'm 70.

**Bot** (in_progress): Thank you, that's helpful. Could you please tell me whether you have any long-term illnesses (such as diabetes or high blood pressure), which medicines you take regularly at present, and whether you have any allergies to medicines, food or anything else?

**Patient** (simulator): Yes, I have high blood pressure and diabetes. I take Telma and Glycomet every day. No allergies that I know of.

**Bot** (in_progress): Thank you for sharing that, it's very helpful. Could you please tell me which vaccines you have taken as an adult, if you remember?

**Patient** (simulator): Flu shot last year. Pneumonia shot about two years ago.

**Bot** (in_progress): Thank you for the vaccine details. Could you tell me whether the knee pain is constant or comes and goes, and how long each episode lasts? Also, please let me know if you have any other symptoms along with the knee pain, and anything else you'd like the doctor to know before the visit.

**Patient** (simulator): It's pretty much constant, mostly when I walk. I don't really have any other symptoms that I know of, and nothing else to add.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 70,
  "chief_complaint": "My knee pain is getting worse",
  "onset": "2 weeks ago",
  "duration": "constant",
  "location": "knee",
  "associated_symptoms": null,
  "conditions": [
    "high blood pressure",
    "diabetes"
  ],
  "medications": [
    "telmisartan (Telma)",
    "metformin (Glycomet)"
  ],
  "allergies": [],
  "vaccinations": [
    "flu shot last year",
    "pneumonia shot about two years ago"
  ]
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-014 | Language: en | Turns: 5

| Field | Value |
|---|---|
| Age | 70 |
| Chief complaint | My knee pain is getting worse |
| Onset | 2 weeks ago |
| Duration | constant |
| Location | knee |
| Other symptoms | not asked |
| Known conditions | high blood pressure, diabetes |
| Current medicines | telmisartan (Telma), metformin (Glycomet) |
| Allergies | none reported |
| Vaccinations | flu shot last year, pneumonia shot about two years ago |

Red flags:
- none

Note:
The patient is a 70-year-old who spoke for themselves.
The main complaint is knee pain that is getting worse, which started about 2 weeks ago.
The pain is constant and mostly occurs when walking, and the patient reported no other symptoms that they know of.
The patient has high blood pressure and diabetes, takes Telma (telmisartan) and Glycomet (metformin) daily, and has no known allergies; they had a flu shot last year and a pneumonia shot about two years ago.
Nothing else reported.
```
