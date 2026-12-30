# hg_acidity

Session 129ed9f8-58d7-4908-a636-1dc71acfd17d · status **awaiting_doctor** · turns 4

**Patient** (fixed): Khana khane ke baad pet me jalan hoti hai, ek hafte se

**Bot** (in_progress): Aapne bataya ki khana khane ke baad pet me jalan hoti hai, shukriya. Kripya apni umar bataiye.

**Patient** (simulator): Main 35 saal ka hoon.

**Bot** (in_progress): Dhanyavaad. Kya aapko koi purani ya lambi chalne wali bimari hai, aur kya aap koi dawai rozana lete hain? Saath hi batayiye ki kisi dawai, khane ya kisi aur cheez se aapko allergy hai ya nahi.

**Patient** (simulator): Koi purani bimari nahi hai. Allergy bhi nahi hai. Kabhi kabhi Pan 40 leta hoon jab jalan zyada hoti hai.

**Bot** (in_progress): Main sirf doctor ke liye aapki jaankari le sakta hoon. Doctor visit ke dauraan aapko salah denge. Agar aapki tabiyat bahut kharab lag rahi hai, to kripya abhi 108 ya 112 par call karein.
> GUARD BLOCK (medicine_name). Original: Aapne bataya ki aap kabhi kabhi Pan 40 lete hain, shukriya. Kya aap bata sakte hain ki yeh jalan har baar kitni der tak rehti hai, ya yeh lagatar rehti hai? Aur kya aur koi baat hai jo aap doctor ko zaroor batana chahte hain?

**Patient** (simulator): Theek hai, aur kuch nahi hai. Bas doctor ko dikhana hai, kab tak slot mil sakta hai?

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 35,
  "chief_complaint": "Khana khane ke baad pet me jalan hoti hai",
  "onset": "1 week ago",
  "duration": null,
  "location": "abdomen",
  "associated_symptoms": [
    "burning sensation after eating"
  ],
  "conditions": [],
  "medications": [
    "pantoprazole (Pan 40)"
  ],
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
| Duration | not asked |
| Location | abdomen |
| Other symptoms | burning sensation after eating |
| Known conditions | none reported |
| Current medicines | pantoprazole (Pan 40) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 35-year-old who spoke for themselves.
Main complaint is a burning feeling in the stomach after eating, which began about 1 week ago.
The only symptom reported is burning in the abdomen after meals; no other symptoms were mentioned and duration of each episode was not collected.
The patient reports no long-term conditions and no allergies, and takes Pan 40 (pantoprazole) occasionally when the burning is worse; vaccines not collected.
Nothing else reported.
```
