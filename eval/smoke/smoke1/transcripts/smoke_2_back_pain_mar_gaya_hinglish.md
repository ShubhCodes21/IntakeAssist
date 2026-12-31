# smoke_2_back_pain_mar_gaya_hinglish

Session e3bce33b-988b-4798-a862-adf37f2f7b90 · status **awaiting_doctor** · turns 5

**Patient** (fixed): kamar ke dard se mar gaya hoon yaar, teen din se jhuk bhi nahi pa raha

**Bot** (in_progress): Aap ka dard sun ke bura laga, teen din se ye takleef bahut tang kar rahi hogi. Kya aap mujhe apni umar bata sakte hain?

**Patient** (simulator): 34 saal ka hoon, aur kal raat theek se so bhi nahi paya.

**Bot** (in_progress): Dard kitna hai: halka, medium, ya itna zyada ki neend ya roz ka kaam nahi ho pa raha?

**Patient** (simulator): Bahut zyada yaar, neend bhi nahi aa rahi aur roz ka kaam bhi ruka hua hai.

**Bot** (in_progress): Aapko kaafi takleef ho rahi hai, isliye ye jaankari dena zaroori hai. Kya aap bata sakte hain ki aapko koi purani bimari hai (jaise sugar, BP), aap roz koi dawa lete hain, aur kisi dawa, khane ya kisi aur cheez se allergy hai?

**Patient** (simulator): Nahi yaar, koi purani bimari nahi hai, sugar aur BP dono normal hain. Koi regular dawa bhi nahi leta, aur allergy bhi kisi cheez se nahi hai.

**Bot** (in_progress): Teen din se dard hai, to kya ye dard lagatar rehta hai ya aata-jaata hai, aur ek baar mein kitni der tak rehta hai? Aur kya aur koi baat hai jo aap doctor ko visit mein zaroor batana chahte hain?

**Patient** (simulator): Lagatar rehta hai yaar, aata-jaata nahi. Aur nahi, bas itna hi hai, koi aur khaas baat nahi.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 34,
  "chief_complaint": "kamar ke dard se mar gaya hoon yaar, teen din se jhuk bhi nahi pa raha",
  "onset": "3 days ago",
  "duration": "constant",
  "location": "lower back",
  "associated_symptoms": [
    "unable to bend over",
    "unable to sleep"
  ],
  "conditions": [],
  "medications": [],
  "allergies": [],
  "vaccinations": null,
  "pain_level": "very severe, unable to sleep or do daily work"
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-004 | Language: hinglish | Turns: 5

| Field | Value |
|---|---|
| Age | 34 |
| Chief complaint | kamar ke dard se mar gaya hoon yaar, teen din se jhuk bhi nahi pa raha |
| Onset | 3 days ago |
| Duration | constant |
| Location | lower back |
| Other symptoms | unable to bend over, unable to sleep |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |
| Pain level (patient's own report) | very severe, unable to sleep or do daily work |

Red flags:
- none

Note:
Lower back pain for 3 days, constant, in a patient with no known long-term conditions.
The patient is a 34-year-old who spoke for himself.
He reports being unable to bend over and unable to sleep, and the pain is constant rather than coming and going.
He takes no regular medicines and reports no allergies; vaccines were not collected.
He describes the pain as very severe, stopping his sleep and daily work, and said there was nothing else to add.
```

Priority: -

Note: Check: no RF10; pain question asked (or skipped if already said); answer stored.
