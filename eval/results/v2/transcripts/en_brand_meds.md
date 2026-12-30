# en_brand_meds

Session 3972faba-567e-46f1-abf6-ba8943e7b7c7 · status **awaiting_doctor** · turns 4

**Patient** (fixed): I've been getting headaches for about a week.

**Bot** (in_progress): Thank you for letting us know about the headaches. Could you please tell me your age?

**Patient** (simulator): I'm 44.

**Bot** (in_progress): Thank you for sharing your age. Could you tell me about any long-term illnesses you have, the regular medicines you take at present, and any allergies you have, including to medicines, food or anything else?

**Patient** (simulator): I have high blood pressure and a thyroid problem. I take Telma 40 and Thyronorm every day. No allergies that I know of.

**Bot** (in_progress): Thank you for the details. Could you tell me how long each headache lasts, whether it comes and goes or stays constant, where you feel the pain, and whether you have any other symptoms along with it? Also, is there anything else you would like the doctor to know?

**Patient** (simulator): The headaches come on in the evenings, and I'd say they last a few hours each time. They're pretty constant while they're there, mostly across the front and temples. I haven't had any other symptoms with them that I've noticed. No, that's everything I wanted to mention.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 44,
  "chief_complaint": "headaches",
  "onset": "1 week ago",
  "duration": "a few hours each time, constant while present",
  "location": "front and temples",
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
| Duration | a few hours each time, constant while present |
| Location | front and temples |
| Other symptoms | not asked |
| Known conditions | high blood pressure, thyroid problem |
| Current medicines | telmisartan (Telma 40), levothyroxine (Thyronorm) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 44-year-old, speaking for themselves.
Main complaint is headaches that started about a week ago, coming on in the evenings.
Each headache lasts a few hours and is constant while present, felt mostly across the front and temples; the patient said they have not noticed any other symptoms with them.
Known conditions are high blood pressure and a thyroid problem; takes Telma 40 (telmisartan) and Thyronorm (levothyroxine) daily; no known allergies; vaccines not collected.
Nothing else reported.
```
