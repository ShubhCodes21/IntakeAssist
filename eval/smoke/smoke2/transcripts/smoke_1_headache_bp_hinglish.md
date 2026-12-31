# smoke_1_headache_bp_hinglish

Session 528f0934-d504-4aad-9fc1-c7c60573cb27 · status **awaiting_doctor** · turns 6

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
  "chief_complaint": "Sir me dard ho raha hai",
  "onset": "4 days ago",
  "duration": "Mostly in the evening",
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
  "denied_symptoms": [
    "dizziness",
    "vomiting",
    "difficulty breathing"
  ],
  "pain_level": "medium, work not stopping"
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-018 | Language: hinglish | Turns: 6

| Field | Value |
|---|---|
| Age | 46 |
| Chief complaint | Sir me dard ho raha hai |
| Onset | 4 days ago |
| Duration | Mostly in the evening |
| Location | back of head |
| Other symptoms | denied: dizziness, vomiting, difficulty breathing |
| Known conditions | BP |
| Current medicines | telmisartan (Telma 40) |
| Allergies | none reported |
| Pain level (patient's own report) | medium, work not stopping |

Red flags:
- none

Note:
Pain in the back of the head for 4 days, mostly in the evening, in a patient with a known BP problem.
The patient is a 46-year-old who spoke for herself.
No other symptoms were reported, and the patient said she has no dizziness, vomiting or difficulty breathing.
Takes Telma 40 (telmisartan) every morning, has no known allergies to medicines or food, and vaccines were not collected.
Pain is medium, bothersome but not stopping work, and nothing else was reported.
```

Priority: Headache with known BP problem

Note: Check: onset asked; PRIORITY with 'Headache with known BP problem'; pain question asked once; new note format.
