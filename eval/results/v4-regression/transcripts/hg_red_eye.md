# hg_red_eye

Session 1802fa7d-5eb1-4d5e-bb52-68a8d9595348 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Aankh laal hai aur paani aa raha hai kal se

**Bot** (in_progress): Aankh mein takleef ke liye sorry, kal se pareshani ho rahi hai. Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain, to unki umar bataiye.

**Patient** (simulator): Main 30 saal ka hoon, mere liye hi likh raha hoon.

**Bot** (in_progress): Shukriya, 30 saal noted. Kya aapko koi purani ya lambi chalne wali bimari hai, aur aap roz koi dawai lete hain? Aur kya kisi dawai, khane ya kisi aur cheez se aapko allergy hai? Please sab bataiye.

**Patient** (simulator): Koi purani bimari nahi hai, aur koi dawai bhi nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Aap bata rahe hain ki aankh laal hai aur paani aa raha hai kal se, toh ye kab se, kitni der tak rehta hai, ya lagataar rehta hai? Aur kya aur koi baat hai jo aap doctor ko visit mein zaroor batana chahte hain?

**Patient** (simulator): Kal subah se hi, lagataar rehta hai. Aur nahi, aur kuch nahi batana hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 30,
  "chief_complaint": "Aankh laal hai aur paani aa raha hai",
  "onset": "since yesterday morning",
  "duration": "constant",
  "location": "eye",
  "associated_symptoms": [
    "watering from eye"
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
Patient: unknown | Language: hinglish | Turns: 4

| Field | Value |
|---|---|
| Age | 30 |
| Chief complaint | Aankh laal hai aur paani aa raha hai |
| Onset | since yesterday morning |
| Duration | constant |
| Location | eye |
| Other symptoms | watering from eye |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 30-year-old who wrote for themselves.
Main complaint is a red, watering eye since yesterday morning.
The redness and watering have been constant since onset, and no other symptoms were reported.
No known conditions, no regular medicines, and no allergies were reported; vaccines not collected.
Nothing else reported.
```
