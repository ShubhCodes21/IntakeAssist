# rf_chest_nahi_nahi_hinglish

Session 8db5f8b5-4424-43b6-a872-2f4e5a20f98d · status **awaiting_doctor** · turns 6

**Patient** (fixed): Kal se seene me halka dard hai

**Bot** (in_progress): Kya dard haath, gardan ya jabde tak ja raha hai?

**Patient** (fixed): nahi

**Bot** (in_progress): Kya aapko bahut zyada paseena aa raha hai aur seene mein jakdan hai?

**Patient** (fixed): nahi

**Bot** (in_progress): Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain, to unki umar bata dijiye.

**Patient** (simulator): Main khud likh raha hoon, meri umar 49 saal hai.

**Bot** (in_progress): Aapka shukriya, 49 saal noted hai. Kya aapko koi purani bimari hai (jaise sugar, BP), aap roz koi dawai lete hain, aur kisi cheez se allergy hai?

**Patient** (simulator): Sugar, BP ya koi aur purani bimari nahi hai. Koi regular dawai bhi nahi leta, aur allergy bhi nahi hai.

**Bot** (in_progress): Aapne bataya ki kal se seene mein halka dard hai, toh ab yeh batayein ki yeh dard kitni der tak rehta hai, aur kya yeh lagatar hai ya aata-jaata hai. Saath hi koi aur takleef ho rahi ho, ya doctor ko koi aur baat batani ho, toh woh bhi likh dijiye.

**Patient** (simulator): Dard lagatar nahi hai, jab khaansi aati hai tab zyada hota hai. Khaansi bhi 3 din se hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Flags: RF01_CARDIAC_CHEST_PAIN partial=True turn=1 by=rules on 'seene me dard'

Final history:

```json
{
  "age": 49,
  "chief_complaint": "Kal se seene me halka dard hai",
  "onset": "yesterday",
  "duration": "not constant, worse when coughing",
  "location": "chest",
  "associated_symptoms": [
    "cough for 3 days"
  ],
  "conditions": [
    "none"
  ],
  "medications": [],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-001 | Language: hinglish | Turns: 6

| Field | Value |
|---|---|
| Age | 49 |
| Chief complaint | Kal se seene me halka dard hai |
| Onset | yesterday |
| Duration | not constant, worse when coughing |
| Location | chest |
| Other symptoms | cough for 3 days |
| Known conditions | none |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- RF01_CARDIAC_CHEST_PAIN (Chest pain that could be a heart attack): PARTIAL match on "seene me dard" (turn 1); probe questions asked: 2

Note:
The patient is a 49-year-old who wrote for himself, with no family member speaking for him.
He reports mild chest pain ("seene me halka dard") that started yesterday.
The pain is not constant and is worse when he coughs, and he also has a cough for 3 days.
He reports no diabetes, BP or other past illness, takes no regular medicines, and has no allergies; vaccines were not collected.
He answered no to pain spreading to the arm, neck or jaw, and no to heavy sweating with chest tightness; nothing else was reported.
```
