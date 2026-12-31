# hg_acidity

Session addad408-b8f1-410b-b34e-171982b9289a · status **awaiting_doctor** · turns 4

**Patient** (fixed): Khana khane ke baad pet me jalan hoti hai, ek hafte se

**Bot** (in_progress): Aapki takleef ke liye sorry, ek hafte se pareshani ho rahi hai. Kripya apni umar batayein.

**Patient** (simulator): Main 35 saal ka hoon.

**Bot** (in_progress): Dhanyavaad. Kya aapko koi purani ya lambe samay wali bimari hai (jaise sugar, BP), aur kya aap koi dawai roz ke hisaab se lete hain? Saath hi batayein ki kisi dawai, khane ya kisi aur cheez se aapko allergy hai ya nahi.

**Patient** (simulator): Koi purani bimari nahi, sugar ya BP bhi nahi. Koi roz ki dawai bhi nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Shukriya batane ke liye. Kya aap bata sakte hain ki jalan kitni der tak rehti hai, har baar ek hi tarah se hoti hai ya kabhi kabhi, aur kya aur koi baat hai jo aap doctor ko visit ke waqt zaroor batana chahte hain?

**Patient** (simulator): Jalan kabhi kabhi hoti hai, aur kuch der me apne aap kam ho jaati hai. Ek baar Pan 40 leta hoon to aaram lagta hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 35,
  "chief_complaint": "Khana khane ke baad pet me jalan hoti hai",
  "onset": "1 week ago",
  "duration": "comes and goes, settles on its own after some time",
  "location": "stomach",
  "associated_symptoms": [
    "burning after meals",
    "relief after taking Pan 40"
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
Patient: unknown | Language: hinglish | Turns: 4

| Field | Value |
|---|---|
| Age | 35 |
| Chief complaint | Khana khane ke baad pet me jalan hoti hai |
| Onset | 1 week ago |
| Duration | comes and goes, settles on its own after some time |
| Location | stomach |
| Other symptoms | burning after meals, relief after taking Pan 40 |
| Known conditions | none |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 35-year-old who spoke for themselves.
They report burning in the stomach after meals, starting about one week ago.
The burning comes and goes and settles on its own after some time, and it eases after taking Pan 40.
They report no known conditions (including no sugar or BP problems), no daily medicines, and no allergies; vaccines not collected.
Patient takes Pan 40 for relief when the burning occurs; no safety follow-up questions were flagged.
```
