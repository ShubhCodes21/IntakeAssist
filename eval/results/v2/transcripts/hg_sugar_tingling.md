# hg_sugar_tingling

Session dbd06f6b-a001-498f-a8f6-c6a7d45047d3 · status **awaiting_doctor** · turns 4

**Patient** (fixed): Pair me jhunjhunahat rehti hai 1 mahine se, sugar bhi check karwana hai

**Bot** (in_progress): Aapki baat samajh gayi, pair mein 1 mahine se jhunjhunahat rehti hai aur sugar check karwani hai. Pehle aap batayein, aapki umar kitni hai?

**Patient** (simulator): 49 saal.

**Bot** (in_progress): Shukriya, 49 saal noted hai. Kya aapko koi purani bimari hai (jaise sugar, BP) ya aap koi dawai regularly leti hain, aur kisi cheez se allergy hai kya?

**Patient** (simulator): Haan, mujhe diabetes hai aur main Glycomet leta hoon. Allergy ki koi problem nahi hai.

**Bot** (in_progress): Shukriya, aapki diabetes aur dawai ki jaankari note kar li hai. Jhunjhunahat kitni der tak rehti hai, yeh har baar kitni der ke liye hoti hai ya lagatar bani rehti hai, aur kya aur koi baat hai jo aap doctor ko bataana chahti hain?

**Patient** (simulator): Lagatar bani rehti hai, subah aur raat dono time pe, kabhi kam nahi hoti. Aur nahi, aur kuch nahi bataana hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 49,
  "chief_complaint": "Pair mein jhunjhunahat rehti hai, sugar bhi check karwana hai",
  "onset": "1 month ago",
  "duration": "constant",
  "location": "foot",
  "associated_symptoms": [
    "tingling"
  ],
  "conditions": [
    "diabetes"
  ],
  "medications": [
    "metformin (Glycomet)"
  ],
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
| Chief complaint | Pair mein jhunjhunahat rehti hai, sugar bhi check karwana hai |
| Onset | 1 month ago |
| Duration | constant |
| Location | foot |
| Other symptoms | tingling |
| Known conditions | diabetes |
| Current medicines | metformin (Glycomet) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 49-year-old who spoke for themselves.
Main complaint is tingling in the foot for the past 1 month, and the patient also wants their sugar checked.
The tingling is constant, present morning and night, and never eases; no other symptoms were reported.
Known diabetes, takes metformin (Glycomet), and reports no allergies; vaccines not collected.
Nothing else reported.
```
