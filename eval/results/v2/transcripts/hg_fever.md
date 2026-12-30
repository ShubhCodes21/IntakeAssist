# hg_fever

Session 6430e3ee-48dc-4153-959d-d482c83d3bfa · status **awaiting_doctor** · turns 4

**Patient** (fixed): Mujhe 2 din se bukhar hai aur badan dard ho raha hai

**Bot** (in_progress): Aapko 2 din se bukhar aur badan dard hai, sorry to hear that. Kripya apni umar batayein, taaki doctor aapki sahi jaanch kar sakein.

**Patient** (simulator): Main 39 saal ka hoon.

**Bot** (in_progress): Shukriya, 39 saal noted hai. Kya aapko koi purani bimari hai (jaise sugar, BP) aur aap koi dawai roz-marra mein le rahe hain? Aur kisi dawai, khane ya kisi aur cheez se allergy hai, to woh bhi bataiye.

**Patient** (simulator): Koi purani bimari nahi hai, sugar ya BP bhi nahi hai. Bukhar aane par Dolo 650 leta hoon, aur koi allergy nahi hai.

**Bot** (in_progress): Shukriya, bukhar aur allergy ki jaankari ke liye. Kya aapka bukhar aur badan dard lagatar bana hai, ya kabhi kam aur kabhi zyada hota hai, aur har baar kitni der tak rehta hai? Aur kya aur koi baat hai jo aap chahte hain ki doctor visit ke waqt jaanein?

**Patient** (simulator): Bukhar kabhi kam aur kabhi zyada hota hai, lekin lagbhag din bhar bana rehta hai. Dolo lene par 4-5 ghante tak aaram milta hai, phir wapas badhta hai. Aur kuch nahi, bas yahi jaanna tha.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 39,
  "chief_complaint": "bukhar hai aur badan dard ho raha hai",
  "onset": "2 days ago",
  "duration": "fever comes and goes through most of the day; Dolo gives relief for 4-5 hours, then it returns",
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
| Chief complaint | bukhar hai aur badan dard ho raha hai |
| Onset | 2 days ago |
| Duration | fever comes and goes through most of the day; Dolo gives relief for 4-5 hours, then it returns |
| Location | not localised |
| Other symptoms | body ache |
| Known conditions | none reported |
| Current medicines | paracetamol (Dolo 650) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 39-year-old who spoke for themselves.
Main complaint is fever with body ache, which started 2 days ago.
Fever varies in intensity but stays most of the day, and the body ache is not localised to one area.
The patient reports no known conditions (no sugar or BP problems), takes Dolo 650 (paracetamol) when feverish, and has no allergies; vaccines not collected.
Dolo gives relief for 4-5 hours before the fever returns; nothing else reported.
```
