# rf_chest_nahi_nahi_hinglish

Session f50fa337-3db2-4682-af48-39c37f99575d · status **awaiting_doctor** · turns 6

**Patient** (fixed): Kal se seene me halka dard hai

**Bot** (in_progress): Kya dard haath, gardan ya jabde tak ja raha hai?

**Patient** (fixed): nahi

**Bot** (in_progress): Kya aapko bahut zyada paseena aa raha hai aur seene mein jakdan hai?

**Patient** (fixed): nahi

**Bot** (in_progress): Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain, to unki umar bata dijiye.

**Patient** (simulator): Main khud likh raha hoon, meri umar 49 saal hai.

**Bot** (in_progress): Aapki baat sun li hai, dhanyavaad. Kya aapko koi purani bimari hai (jaise sugar ya BP), aur aap roz koi dawai lete hain? Saath hi batayiye ki kisi cheez se allergy hai kya, dawai, khane ya kisi aur cheez se.

**Patient** (simulator): Nahi, koi purani bimari nahi hai, aur koi dawai roz nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Aap ko kal se seene mein halka dard hai, woh kitni der tak rehta hai, aur kya yeh bheeg-bheeg kar aata hai ya lagataar rehta hai? Saath hi koi aur takleef ho to batayiye, aur doctor ke liye aur koi baat jo aap bataana chahte hain woh bhi bata dijiye.

**Patient** (simulator): Kal se hi hai, lekin lagataar nahi rehta. Jab khansi aati hai tab zyada hota hai. Aur 3 din se khansi bhi hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Flags: RF01_CARDIAC_CHEST_PAIN partial=True turn=1 by=rules on 'seene me dard'

Final history:

```json
{
  "age": 49,
  "chief_complaint": "Kal se seene me halka dard hai",
  "onset": "since yesterday",
  "duration": "comes and goes, not constant; worse when coughing",
  "location": "chest",
  "associated_symptoms": [
    "cough for 3 days"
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
Patient: SYN-001 | Language: hinglish | Turns: 6

| Field | Value |
|---|---|
| Age | 49 |
| Chief complaint | Kal se seene me halka dard hai |
| Onset | since yesterday |
| Duration | comes and goes, not constant; worse when coughing |
| Location | chest |
| Other symptoms | cough for 3 days |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- RF01_CARDIAC_CHEST_PAIN (Chest pain that could be a heart attack): PARTIAL match on "seene me dard" (turn 1); probe questions asked: 2

Note:
The patient is a 49-year-old who wrote for himself; no family member was speaking for him.
He reports mild chest pain since yesterday that comes and goes rather than staying constant.
He also has a cough for 3 days, and the chest pain is worse when he coughs.
He reports no known conditions, no daily medicines and no allergies; vaccines were not collected.
On safety questions he said no to pain spreading to the arm, neck or jaw, and no to heavy sweating with chest tightness.
```
