# hg_child_cold

Session 0246edb6-46ea-46e8-9bd0-e464689150e7 · status **awaiting_doctor** · turns 3

**Patient** (fixed): Mere bete ko 3 din se zukaam aur gala kharab hai, 13 saal ka hai

**Bot** (in_progress): Bete ke liye fikar hona swabhavik hai, main kuch baatein note kar leti hoon. Kya bete ko koi purani bimari hai (jaise diabetes, high BP), woh koi dawai regularly leta hai, aur kisi cheez se allergy hai (dawai, khana ya kuch aur)?

**Patient** (simulator): Haan ji, use asthma hai aur woh zaroorat padne par Asthalin inhaler leta hai. Diabetes ya BP nahi hai, aur koi allergy bhi nahi hai.

**Bot** (in_progress): Theek hai, asthma aur inhaler ki jaankari note kar li hai. Kya aap bata sakte hain ki gala aur zukaam ki takleef din bhar lagatar rehti hai ya kabhi kabhi aati-jaati hai, aur is ke alawa koi aur baat hai jo aap chahte hain ki doctor sahab ko pata ho?

**Patient** (simulator): Lagatar rehti hai ji, subah se shaam tak gala dukhta hai aur naak bahut behti hai. Aur kuch nahi bताना hai, bas itna chahti hoon ki doctor sahab dekh lein ki saans mein koi takleef toh nahi.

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
    "nasal discharge"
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
| Other symptoms | runny nose, nasal discharge |
| Known conditions | asthma |
| Current medicines | Asthalin inhaler |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 13-year-old boy, and his mother spoke for him.
He has had a cold and sore throat for 3 days, in the mother's words "zukaam aur gala kharab".
The sore throat and runny nose with a lot of nasal discharge are constant from morning to evening, and the throat hurts.
He has asthma and uses an Asthalin inhaler when needed; he has no diabetes or high BP, no known allergies, and vaccines were not collected.
The mother wants the doctor to check whether he has any breathing trouble; she did not report any breathing symptoms herself.
```
