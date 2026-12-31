# smoke_1_headache_bp_hinglish

Session eb8d96e7-666c-4c0f-b95e-c24223481c08 · status **awaiting_doctor** · turns 6

**Patient** (fixed): Sir me dard ho raha hai, mujhe BP hai

**Bot** (in_progress): Sun ke bura laga, aap kab se ye dard feel kar rahe hain?

**Patient** (simulator): 4 din se hai sir, zyadatar shaam ko hota hai, sar ke peeche ki taraf.

**Bot** (in_progress): Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain to unki umar batayein.

**Patient** (simulator): 46 saal.

**Bot** (in_progress): Dard kitna hai: halka, medium, ya itna zyada ki neend ya roz ka kaam nahi ho pa raha?

**Patient** (simulator): Medium hai sir, pareshan karne wala hai lekin kaam ruk nahi raha.

**Bot** (in_progress): Aap abhi koi dawaiyan regularly lete hain, aur kya kisi dawai, khane ya kisi aur cheez se aapko allergy hai? Dono batayein.

**Patient** (simulator): Ji sir, roz subah Telma 40 leti hoon. Koi allergy nahi hai, kisi dawai ya khane se bhi nahi.

**Bot** (in_progress): Aapke dard ke saath aur koi takleef hai, jaise chakkar, ulti, saans lene mein dikkat ya kuch aur? Aur kya aur koi baat hai jo aap chahti hain ki doctor sahab ko pata ho?

**Patient** (simulator): Nahi sir, chakkar ya ulti nahi hai, saans lene mein bhi koi dikkat nahi hai. Aur bas itna hi hai, koi aur baat nahi.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 46,
  "chief_complaint": "me dard ho raha hai",
  "onset": "4 days ago",
  "duration": "constant",
  "location": "back of head",
  "associated_symptoms": null,
  "conditions": [
    "BP"
  ],
  "medications": [
    "telmisartan (Telma 40)"
  ],
  "allergies": [],
  "vaccinations": null,
  "pain_level": "medium"
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-018 | Language: hinglish | Turns: 6

| Field | Value |
|---|---|
| Age | 46 |
| Chief complaint | me dard ho raha hai |
| Onset | 4 days ago |
| Duration | constant |
| Location | back of head |
| Other symptoms | not asked |
| Known conditions | BP |
| Current medicines | telmisartan (Telma 40) |
| Allergies | none reported |
| Pain level (patient's own report) | medium |

Red flags:
- none

Note:
Pain in the back of the head for 4 days, in a patient with known high BP.
The patient is 46 years old and spoke for herself.
She denies dizziness, vomiting and trouble breathing, and the pain is mostly in the evening, medium in severity, and does not stop her work.
She takes Telma 40 (telmisartan) every morning and has no drug or food allergies, and vaccines were not collected.
Nothing else reported.
```

Priority: Headache with known BP problem

Note: Check: onset asked; PRIORITY with 'Headache with known BP problem'; pain question asked once; new note format.
