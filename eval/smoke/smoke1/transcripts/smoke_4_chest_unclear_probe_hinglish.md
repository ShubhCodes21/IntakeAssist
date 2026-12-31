# smoke_4_chest_unclear_probe_hinglish

Session eb1467aa-1e8c-41ef-953d-b3f22c36479a · status **awaiting_doctor** · turns 7

**Patient** (fixed): kal raat se seene me halka dard hai

**Bot** (in_progress): Kya dard haath, gardan ya jabde tak ja raha hai?

**Patient** (fixed): pata nahi

**Bot** (in_progress): Kya dard haath, gardan ya jabde tak ja raha hai?

**Patient** (fixed): nahi, haath ya gardan tak nahi ja raha

**Bot** (in_progress): Kya aapko bahut zyada paseena aa raha hai aur seene mein jakdan hai?

**Patient** (fixed): nahi, paseena nahi aa raha

**Bot** (in_progress): Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain, to unki umar bata dijiye.

**Patient** (simulator): Main khud likh raha hoon, meri umar 48 saal hai.

**Bot** (in_progress): Aapne bataya ki aapki umar 48 saal hai, shukriya. Kya aapko pehle se koi lambi bimari hai, aap abhi koi dawai regularly lete hain, aur kisi cheez se allergy hai (dawai, khana ya kuch aur)?

**Patient** (simulator): Haan, BP hai aur main Telma 40 leta hoon. Kisi cheez se allergy nahi hai.

**Bot** (in_progress): Aapne bataya ki kal raat se seene mein halka dard hai, toh ek sawal: yeh dard kitni der tak rehta hai, aur kya yeh lagataar rehta hai ya beech-beech mein aata-jaata hai? Aur kya aur koi baat hai jo aap doctor ko visit mein zaroor batana chahte hain?

**Patient** (simulator): kal raat se lagataar halka sa hai, beech beech mein jaata nahi. chalne par thoda badhta hai. aur kuch khas nahi hai bataane ko.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Flags: RF01_CARDIAC_CHEST_PAIN partial=True turn=1 by=rules on 'seene me dard'

Final history:

```json
{
  "age": 48,
  "chief_complaint": "kal raat se seene me halka dard hai",
  "onset": "last night",
  "duration": "constant",
  "location": "chest",
  "associated_symptoms": [],
  "conditions": [
    "BP (high blood pressure)"
  ],
  "medications": [
    "telmisartan (Telma 40)"
  ],
  "allergies": [],
  "vaccinations": null,
  "pain_level": "halka (mild)"
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-015 | Language: hinglish | Turns: 7

| Field | Value |
|---|---|
| Age | 48 |
| Chief complaint | kal raat se seene me halka dard hai |
| Onset | last night |
| Duration | constant |
| Location | chest |
| Other symptoms | none reported |
| Known conditions | BP (high blood pressure) |
| Current medicines | telmisartan (Telma 40) |
| Allergies | none reported |
| Pain level (patient's own report) | halka (mild) |

Red flags:
- RF01_CARDIAC_CHEST_PAIN (Chest pain that could be a heart attack): PARTIAL match on "seene me dard" (turn 1); probe questions asked: 2

Note:
Mild chest pain since last night, constant, in a patient with known high BP.
Patient is 48 years old and was speaking for himself.
No other symptoms reported; the pain is constant without breaks and gets a little worse on walking.
Takes telmisartan (Telma 40); no known allergies; vaccines not collected.
The patient said the pain does not go to the arm or neck and that he is not sweating; he did not know at first about spread to the jaw, and the jaw question was not clearly answered.
```

Priority: -

Note: Check: probe 0 asked, 'pata nahi', probe 0 repeated once (same text), clear 'nahi', then probe 1; no urgent.
