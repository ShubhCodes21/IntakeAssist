# hg_child_cold

Session 32cb3f55-28d1-4aeb-8524-908a73f0b8f1 · status **awaiting_doctor** · turns 3

**Patient** (fixed): Mere bete ko 3 din se zukaam aur gala kharab hai, 13 saal ka hai

**Bot** (in_progress): Aap ke bete ko 3 din se zukaam aur gala kharab hai, ye jaankar fikar hui hogi, doctor visit mein sab dekh lenge. Pehle ye bataiye: kya bete ko koi purani bimari hai (jaise diabetes, high BP, asthma), koi dawai regularly chalti hai, aur kisi dawai, khane ya kisi aur cheez se allergy hai?

**Patient** (simulator): Haan ji, bete ko asthma hai. Asthalin inhaler leta hai jab zaroorat padti hai. Allergy koi nahi hai.

**Bot** (in_progress): Main sirf doctor ke liye aapki jaankari le sakta hoon. Is baare mein doctor aapko visit ke dauraan salah denge.
> GUARD BLOCK (medicine_name). Original: Theek hai ji, asthma aur Asthalin inhaler ka note kar liya hai. Ab bataiye, bete ko jab bhi zukaam ya gala kharab hota hai to kitni der tak rehta hai, ya ye lagataar rehta hai? Aur takleef sirf gale mein hai ya seene, naak ya kisi aur jagah bhi hai? Aur koi aur baat hai jo aap doctor ko zaroor batana chahte hain?

**Patient** (simulator): Theek hai ji. Aur kuch bataana ho to batayein, warna bas itna hi hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 13,
  "chief_complaint": "zukaam aur gala kharab hai",
  "onset": "3 days ago",
  "duration": null,
  "location": null,
  "associated_symptoms": [
    "cold",
    "sore throat"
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
| Duration | not asked |
| Location | not asked |
| Other symptoms | cold, sore throat |
| Known conditions | asthma |
| Current medicines | Asthalin inhaler |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 13-year-old boy, and his parent was speaking for him.
He has had a cold (zukaam) and sore throat for 3 days.
No other symptoms were reported, and location was not collected.
He has asthma and uses an Asthalin inhaler when needed; the parent reported no allergies, and vaccines were not collected.
Nothing else reported.
```
