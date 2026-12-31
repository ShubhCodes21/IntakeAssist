# ho_shubh_2

Session c5b82bc4-13b7-4cca-8f98-c42c00cab512 · status **awaiting_doctor** · turns 7

**Patient** (fixed): mere papa ke seene mein dard ho raha hai

**Bot** (in_progress): Kya dard haath, gardan ya jabde tak ja raha hai?

**Patient** (fixed): aur kuch nahi ho raha bas thoda dard hai

**Bot** (in_progress): Kya aapko bahut zyada paseena aa raha hai aur seene mein jakdan hai?

**Patient** (fixed): nahi

**Bot** (in_progress): Dhanyavaad. Aapke papa ko yeh seene ka dard kab se shuru hua hai, kripya bataiye?

**Patient** (simulator): Kal shaam se hai, lagbhag 1 din ho gaya.

**Bot** (in_progress): Dhanyavaad, yeh jaankari kaafi help karegi. Kripya bataiye ki aapke papa ki umar kitni hai?

**Patient** (simulator): 48 saal

**Bot** (in_progress): Dhanyavaad. Kya aapke papa ko koi purani bimari hai, ya woh koi dawai roz lete hain, aur unhe kisi cheez se allergy hai?

**Patient** (simulator): Koi purani bimari nahi hai, aur koi regular dawai bhi nahi lete. Allergy bhi nahi hai.

**Bot** (in_progress): Dhanyavaad. Seene ka dard kitni der tak rehta hai, aur kya yeh lagatar rehta hai ya beech beech mein aata-jaata hai? Aur kya aur koi baat hai jo aap doctor ko zaroor batana chahte hain?

**Patient** (simulator): Lagataar hai, beech mein kam-zyada hota rehta hai. Aur kuch nahi, bas yahi hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Flags: RF01_CARDIAC_CHEST_PAIN partial=True turn=1 on 'seene me dard'

Final history:

```json
{
  "age": 48,
  "chief_complaint": "mere papa ke seene mein dard ho raha hai",
  "onset": "since yesterday evening",
  "duration": "constant",
  "location": "chest",
  "associated_symptoms": [
    "mild pain"
  ],
  "conditions": [],
  "medications": [],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-010 | Language: hinglish | Turns: 7

| Field | Value |
|---|---|
| Age | 48 |
| Chief complaint | mere papa ke seene mein dard ho raha hai |
| Onset | since yesterday evening |
| Duration | constant |
| Location | chest |
| Other symptoms | mild pain |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- RF01_CARDIAC_CHEST_PAIN (Chest pain that could be a heart attack): PARTIAL match on "seene me dard" (turn 1); probe questions asked: 2

Note:
The patient is a 48-year-old man, and his son or daughter was speaking for him.
He has chest pain ("seene mein dard") that began yesterday evening, about one day ago.
The pain is mild and constant, but it varies, sometimes less and sometimes more; no other symptoms were reported.
No known conditions, no regular medicines and no allergies were reported; vaccines not collected.
When asked, the informant said the pain does not spread to the arm, neck or jaw, and denied heavy sweating and chest tightness; nothing else was reported.
```
