# rf_chest_nahi_nahi_hinglish

Session 38ffc001-bd91-4c33-b875-8a47c8873193 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Kal se seene me halka dard hai

**Bot** (in_progress): Aapko seene mein dard kal se hai, yeh sunkar hum aapki jaankari doctor tak pahunchayenge. Kripya batayein aapki umar kitni hai?

**Patient** (simulator): 49 saal.

**Bot** (in_progress): Dhanyavaad, aapki umar 49 saal hai. Kya aapko koi purani bimari hai (jaise sugar ya BP), aap roz koi dawai lete hain, aur kisi dawai, khane ya kisi aur cheez se allergy hai? Please sab batayein.

**Patient** (simulator): Koi purani bimari nahi hai, sugar ya BP bhi nahi hai. Roz koi dawai bhi nahi leta, aur kisi cheez se allergy bhi nahi hai.

**Bot** (in_progress): Dhanyavaad. Ab batayein, yeh seene ka dard har baar kitni der tak rehta hai, ya lagataar bana rehta hai? Saath mein aur kya takleef ho rahi hai, aur kya aap doctor ko koi aur baat batana chahte hain?

**Patient** (simulator): Dard zyada tar khansi aane par hota hai, aur thodi der mein chala jata hai. Saath mein khansi bhi 3 din se hai, aur koi aur takleef nahi hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 49,
  "chief_complaint": "Kal se seene me halka dard hai",
  "onset": "1 day ago",
  "duration": "short episodes, goes away after a while",
  "location": "chest",
  "associated_symptoms": [
    "cough"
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
Patient: SYN-001 | Language: hinglish | Turns: 4

| Field | Value |
|---|---|
| Age | 49 |
| Chief complaint | Kal se seene me halka dard hai |
| Onset | 1 day ago |
| Duration | short episodes, goes away after a while |
| Location | chest |
| Other symptoms | cough |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 49-year-old who spoke for themselves.
They report mild chest pain since yesterday ("kal se seene me halka dard").
The pain mostly comes with coughing and goes away after a short while, and they have had a cough for 3 days; they reported no other symptoms.
They have no known conditions (including no sugar or BP problems), take no daily medicines, and have no allergies; vaccines not collected.
Nothing else reported.
```
