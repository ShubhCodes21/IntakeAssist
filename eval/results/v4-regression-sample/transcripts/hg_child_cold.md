# hg_child_cold

Session c1aaff2b-a6b6-4729-9840-45293cc3ca8b · status **awaiting_doctor** · turns 3

**Patient** (fixed): Mere bete ko 3 din se zukaam aur gala kharab hai, 13 saal ka hai

**Bot** (in_progress): Bachche ke liye aap fikar mat kariye, doctor visit mein sab dekhenge. Pehle yeh batayein ki bachche ko koi purani bimari hai jaise sugar ya BP, woh koi dawa roz leta hai ya nahi, aur kisi dawa, khane ya kisi aur cheez se allergy hai ya nahi?

**Patient** (simulator): Use asthma hai, Asthalin inhaler leta hai zaroorat padne par. Koi allergy nahi hai.

**Bot** (in_progress): Bachche ke asthma aur inhaler ki jaankari ke liye shukriya. Ab batayein, bachche ko jo zukaam aur gala kharab hai, woh kaisa rehta hai, kya yeh lagataar rehta hai ya beech-beech mein aata hai, aur iske alawa aur kya dikkat hai jo aap doctor ko zaroor batana chahte hain?

**Patient** (simulator): Lagataar hi rehta hai, subah se shaam tak gala dukhta hai aur naak bahut behti hai. Raat ko thodi khansi bhi badh jaati hai. Aur kuch khaas nahi hai bataane ko.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 13,
  "chief_complaint": "zukaam aur gala kharab hai",
  "onset": "3 days ago",
  "duration": "constant",
  "location": "throat",
  "associated_symptoms": [
    "runny nose",
    "cough worse at night"
  ],
  "conditions": [
    "asthma"
  ],
  "medications": [
    "Asthalin inhaler"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-006 | Language: hinglish | Turns: 3

| Field | Value |
|---|---|
| Age | 13 |
| Chief complaint | zukaam aur gala kharab hai |
| Onset | 3 days ago |
| Duration | constant |
| Location | throat |
| Other symptoms | runny nose, cough worse at night |
| Known conditions | asthma |
| Current medicines | Asthalin inhaler |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 13-year-old boy, and his parent was speaking for him.
He has had a cold and sore throat (zukaam aur gala kharab) for 3 days.
He also has a runny nose and a cough that gets worse at night; the throat pain is constant from morning to evening.
He has asthma and uses an Asthalin inhaler when needed; no allergies were reported; vaccines not collected.
Nothing else reported.
```
