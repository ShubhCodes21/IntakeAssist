# hg_red_eye

Session 2cb296e4-58ed-409f-b930-ab8118550724 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Aankh laal hai aur paani aa raha hai kal se

**Bot** (in_progress): Aapki aankh laal hai aur paani aa raha hai, yeh sun kar afsos hua. Doctor aapko visit ke time sahi salah denge; pehle bataiye, aapki umar kitni hai?

**Patient** (simulator): 30 saal.

**Bot** (in_progress): Shukriya, 30 saal noted hai. Ab bataiye, kya aapko koi purani bimari hai (jaise diabetes ya high BP), aap koi dawai roz lete hain, aur kisi cheez se allergy hai (dawai, khana ya kuch aur)?

**Patient** (simulator): Koi purani bimari nahi hai, aur koi dawai bhi nahi leta. Allergy bhi koi nahi hai.

**Bot** (in_progress): Shukriya, ab bataiye ki yeh problem har baar kitni der tak rehti hai, ya yeh lagatar rehti hai? Aur kya aur koi baat hai jo aap chahte hain ki doctor ko pata ho?

**Patient** (simulator): Lagatar rehti hai, subah se raat tak aankh laal aur paani aata rehta hai. Aur kuch bhi nahi, bas itna hi.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 30,
  "chief_complaint": "Aankh laal hai aur paani aa raha hai",
  "onset": "1 day ago",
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
| Onset | 1 day ago |
| Duration | constant |
| Location | eye |
| Other symptoms | watering from eye |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is 30 years old and spoke for themselves.
The main complaint is a red eye with watering, which started 1 day ago.
The redness and watering are constant from morning to night, and the location is the eye; no other symptoms were reported, but it is not stated which eye is affected.
The patient reports no known conditions, no regular medicines and no allergies; vaccines were not collected.
Nothing else reported.
```
