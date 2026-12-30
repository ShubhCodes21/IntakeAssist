# hg_acidity

Session a78ac304-c5fc-4c79-a443-e676a1b6c532 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Khana khane ke baad pet me jalan hoti hai, ek hafte se

**Bot** (in_progress): Aap ka bahut shukriya batane ke liye. Kripya apni umar bataiye (agar kisi aur ke liye likh rahe hain to unki umar).

**Patient** (simulator): 35 saal.

**Bot** (in_progress): Shukriya, aapki umar 35 saal note kar li hai. Kya aapko koi purani bimari hai (jaise diabetes ya high BP), aap koi dawai roz lete hain, aur kisi dawai, khane ya kisi aur cheez se allergy hai?

**Patient** (simulator): Koi purani bimari nahi hai, na diabetes na BP. Koi roz ki dawai bhi nahi leta, aur allergy bhi nahi hai.

**Bot** (in_progress): Shukriya, ye sab note kar liya hai. Kya ye jalan har baar kitni der tak rehti hai, ya ye lagatar rehti hai? Aur kya aur koi baat hai jo aap chahte hain ki doctor sahab jaane?

**Patient** (simulator): Kabhi kabhi 1-2 ghante tak rehti hai, aur kabhi kabhi Pan 40 lene se thodi kam hoti hai. Aur kuch nahi hai, bas yahi batana tha.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 35,
  "chief_complaint": "Khana khane ke baad pet me jalan hoti hai",
  "onset": "1 week ago",
  "duration": "1-2 hours",
  "location": "stomach",
  "associated_symptoms": [
    "burning relieved partly by Pan 40"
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
| Age | 35 |
| Chief complaint | Khana khane ke baad pet me jalan hoti hai |
| Onset | 1 week ago |
| Duration | 1-2 hours |
| Location | stomach |
| Other symptoms | burning relieved partly by Pan 40 |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 35-year-old who spoke for themselves.
Main complaint is burning in the stomach after eating, which started about 1 week ago.
The burning is in the stomach and lasts 1-2 hours at times, and no other symptoms were reported.
No known conditions (patient said no diabetes or BP), no daily medicines, and no allergies; vaccines not collected.
The patient has taken Pan 40 at times, which eased the burning a little; dose and how often not collected.
```
