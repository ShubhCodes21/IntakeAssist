# hg_red_eye

Session e06e9fb2-f4ff-4c17-af40-10ea96c75342 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Aankh laal hai aur paani aa raha hai kal se

**Bot** (in_progress): Aapki aankh ki takleef ke baare mein batane ke liye shukriya. Kya aap mujhe apni umar bata sakte hain?

**Patient** (simulator): Main 30 saal ka hoon.

**Bot** (in_progress): Shukriya, aapki umar 30 saal note kar li hai. Kya aapko koi purani ya lambi chalne wali bimari hai, aur aap roz koi dawai lete hain? Saath hi batayein ki kisi dawai, khane ya kisi aur cheez se aapko allergy hai ya nahi.

**Patient** (simulator): Koi purani bimari nahi hai, aur main koi dawai nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Shukriya, ye jaankari kaam aayegi. Aankh ki takleef ke baare mein batayein: ye problem kitni der tak rehti hai, ya ye lagatar hai, aur aankh mein exactly kahan takleef ho rahi hai? Aur koi aur baat jo aap doctor ko batana chahte hain, to zaroor bataiye.

**Patient** (simulator): Kal subah se lagatar hai, din bhar thodi thodi takleef rehti hai. Dono aankhon mein laali hai, aur khaas kar andar ke kone mein khujli aur chubhan jaisi feeling hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 30,
  "chief_complaint": "Aankh laal hai aur paani aa raha hai",
  "onset": "since yesterday morning",
  "duration": "constant",
  "location": "both eyes",
  "associated_symptoms": [
    "itching in inner corner of eye",
    "burning sensation in eye",
    "watery discharge from eye"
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
| Location | both eyes |
| Other symptoms | itching in inner corner of eye, burning sensation in eye, watery discharge from eye |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 30-year-old who spoke for themselves.
They report red, watery eyes ("aankh laal hai aur paani aa raha hai") that started yesterday morning.
They also report itching and a burning or pricking feeling, especially in the inner corner, in both eyes, constant since yesterday morning with mild discomfort through the day.
They report no known conditions, no regular medicines and no allergies; vaccines were not collected.
Nothing else reported.
```
