# hg_fever

Session 68b8f579-7780-439b-ae61-3e6544ed8c2c · status **awaiting_doctor** · turns 4

**Patient** (fixed): Mujhe 2 din se bukhar hai aur badan dard ho raha hai

**Bot** (in_progress): Aapko 2 din se bukhar aur badan dard hai, ye sunkar afsos hua. Kripya bataiye aapki umar kitni hai?

**Patient** (simulator): Main 39 saal ka hoon.

**Bot** (in_progress): Shukriya, 39 saal noted hai. Kya aapko koi purani bimari hai jaise diabetes ya high BP, aur kya aap koi dawai roz/regularly lete hain? Saath hi batayein ki kisi dawai, khane ya kisi aur cheez se aapko allergy hai ya nahi.

**Patient** (simulator): Koi purani bimari nahi hai, aur koi regular dawai bhi nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Shukriya, ye jaankari kaam aayegi. Kya bukhar aur badan dard har baar kitni der tak rehta hai, ya lagataar rehta hai? Aur kya aur koi baat hai jo aap chahte hain ki doctor sahab jaanein?

**Patient** (simulator): Lagataar rehta hai, kabhi kam kabhi zyada. Fever aata hai toh Dolo 650 le leta hoon. Aur kuch nahi, bas yahi bataana tha.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 39,
  "chief_complaint": "Mujhe 2 din se bukhar hai aur badan dard ho raha hai",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "not localised",
  "associated_symptoms": [
    "body ache"
  ],
  "conditions": [],
  "medications": [
    "paracetamol (Dolo 650)"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-008 | Language: hinglish | Turns: 4

| Field | Value |
|---|---|
| Age | 39 |
| Chief complaint | Mujhe 2 din se bukhar hai aur badan dard ho raha hai |
| Onset | 2 days ago |
| Duration | constant |
| Location | not localised |
| Other symptoms | body ache |
| Known conditions | none reported |
| Current medicines | paracetamol (Dolo 650) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 39-year-old who spoke for themselves; no family member was speaking for them.
Main complaint is fever for 2 days (bukhar), and it has been constant, sometimes less and sometimes more.
Other symptom is body ache, not localised to one area.
No known conditions, no regular medicines, and no allergies reported; the patient takes Dolo 650 (paracetamol) when the fever comes; vaccines not collected.
Nothing else reported.
```
