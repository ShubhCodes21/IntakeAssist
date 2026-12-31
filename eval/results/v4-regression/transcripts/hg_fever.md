# hg_fever

Session 13c68fdb-7bbc-4acf-b131-7a92c5cc76aa · status **awaiting_doctor** · turns 4

**Patient** (fixed): Mujhe 2 din se bukhar hai aur badan dard ho raha hai

**Bot** (in_progress): Aapko 2 din se bukhar aur badan dard ho raha hai, iske liye sorry. Kripya bataiye aapki umar kitni hai?

**Patient** (simulator): Main 39 saal ka hoon.

**Bot** (in_progress): Shukriya, 39 saal noted. Kya aapko koi purani bimari hai (jaise sugar ya BP), aap roz koi dawai lete hain, aur kisi cheez se allergy hai?

**Patient** (simulator): Koi purani bimari nahi hai, sugar ya BP bhi nahi. Koi roz ki dawai bhi nahi leta, aur allergy bhi nahi hai. Bas bukhar aane pe Dolo 650 leta hoon.

**Bot** (in_progress): Shukriya, ye sab note kar liya hai. Kya aapka bukhar har baar kitne din tak rehta hai, ya ye lagatar bana rehta hai? Aur kya koi aur baat hai jo aap doctor ko visit ke waqt zaroor batana chahte hain?

**Patient** (simulator): Bukhar lagatar bana hua hai, 2 din se utra nahi hai. Aur nahi, bas yahi batana tha.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 39,
  "chief_complaint": "Bukhar hai aur badan dard ho raha hai",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "not localised",
  "associated_symptoms": [
    "body ache"
  ],
  "conditions": [
    "[]"
  ],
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
| Chief complaint | Bukhar hai aur badan dard ho raha hai |
| Onset | 2 days ago |
| Duration | constant |
| Location | not localised |
| Other symptoms | body ache |
| Known conditions | [] |
| Current medicines | paracetamol (Dolo 650) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 39-year-old who spoke for himself.
He reports fever and body ache that started 2 days ago.
The fever has been constant and has not come down in 2 days; the body ache is not localised to one area.
He reports no known conditions (including no sugar or BP problems), no daily medicines, and no allergies; he takes Dolo 650 (paracetamol) when he has a fever, and vaccines were not collected.
Nothing else reported.
```
