# elderly_knee_en

Session 6523bb6c-0ca4-4a04-8f7f-b22557c89dc6 · status **awaiting_doctor** · turns 5

**Patient** (fixed): My knee pain is getting worse, it's been about 2 weeks.

**Bot** (in_progress): Thank you for letting us know about your knee. Could you please tell me your age?

**Patient** (simulator): I'm 70.

**Bot** (in_progress): Thank you for sharing your age. Could you tell me about any long-term illnesses you have, the medicines you take regularly at present, and any allergies you have (to medicines, food, or anything else)?

**Patient** (simulator): I have high blood pressure and diabetes. I take Telma and Glycomet every day. No allergies that I know of.

**Bot** (in_progress): Thank you for sharing that. Could you tell me which vaccines you have received as an adult, and whether you remember roughly when you had them?

**Patient** (simulator): I had my flu shot last year. I had the pneumonia vaccine about two years ago.

**Bot** (in_progress): Thank you for sharing that. Could you tell me whether the knee pain is constant or comes and goes, and how long each episode lasts? Also, please let us know about any other symptoms you have along with the knee pain, and anything else you would like the doctor to know before your visit.

**Patient** (simulator): It's pretty much constant now, it doesn't really go away. No other symptoms that I've noticed. Nothing else for the doctor, I think.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 70,
  "chief_complaint": "My knee pain is getting worse",
  "onset": "2 weeks ago",
  "duration": "constant",
  "location": "knee",
  "associated_symptoms": [],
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
    "pneumonia vaccine about 2 years ago"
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
| Other symptoms | none reported |
| Known conditions | high blood pressure, diabetes |
| Current medicines | telmisartan (Telma), metformin (Glycomet) |
| Allergies | none reported |
| Vaccinations | flu shot last year, pneumonia vaccine about 2 years ago |

Red flags:
- none

Note:
The patient is a 70-year-old who spoke for themselves.
Main complaint is knee pain that is getting worse, which started about 2 weeks ago.
The pain is constant and does not go away; the patient noticed no other symptoms, and which knee is affected was not collected.
Known conditions are high blood pressure and diabetes; current medicines are telmisartan (Telma) and metformin (Glycomet) daily; no known allergies; flu shot last year and pneumonia vaccine about 2 years ago.
Nothing else reported.
```
