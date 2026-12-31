# elderly_knee_en

Session 23e9e890-6700-497e-8c51-e90e9b3cb385 · status **awaiting_doctor** · turns 5

**Patient** (fixed): My knee pain is getting worse, it's been about 2 weeks.

**Bot** (in_progress): I'm sorry your knee pain is getting worse. Could you tell me your age?

**Patient** (simulator): I'm 70.

**Bot** (in_progress): Thank you for sharing your age. Could you tell me about any long-term illnesses you have, the medicines you take regularly at present, and whether you have any allergies to medicines, food, or anything else?

**Patient** (simulator): I have high blood pressure and diabetes. I take Telma and Glycomet every day. No allergies that I know of.

**Bot** (in_progress): Thank you for these details. Could you tell me which vaccines you have received as an adult, and whether you remember roughly when you had them?

**Patient** (simulator): I had a flu shot last year. I had the pneumonia vaccine about two years ago.

**Bot** (in_progress): I'm sorry the pain has been getting worse. Could you tell me whether the knee pain is constant or comes and goes, and how long each episode lasts? Also, please let me know about any other symptoms you have along with the knee pain, and anything else you would like the doctor to know before your visit.

**Patient** (simulator): It's pretty much constant, doesn't really go away. Walking is the worst part. I don't have any other symptoms that I've noticed, and nothing else I can think of for the doctor.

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
| Other symptoms | not asked |
| Known conditions | high blood pressure, diabetes |
| Current medicines | telmisartan (Telma), metformin (Glycomet) |
| Allergies | none reported |
| Vaccinations | flu shot last year, pneumonia vaccine about 2 years ago |

Red flags:
- none

Note:
The patient is a 70-year-old who spoke for themselves.
They report knee pain that is getting worse, starting about 2 weeks ago.
The pain is constant and worst when walking; they have not noticed any other symptoms, and which knee is affected was not collected.
They have high blood pressure and diabetes, take telmisartan (Telma) and metformin (Glycomet) daily, and know of no allergies; they had a flu shot last year and a pneumonia vaccine about 2 years ago.
Nothing else reported.
```
