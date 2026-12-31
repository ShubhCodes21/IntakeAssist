# v4_07_child_mild_fever_hinglish

Session 12b5eac0-ff7b-4079-8024-64d52ae5f832 · status **awaiting_doctor** · turns 6

**Patient** (fixed): bete ko kal se halka bukhar hai, par khel raha hai aur kha bhi raha hai

**Bot** (in_progress): Bete ke bukhar ke liye aapki madad karne ke liye, kripya bataiye bete ki umar kitni hai?

**Patient** (simulator): Bete ki umar 5 saal hai.

**Bot** (in_progress): Kya kisi doctor ne aapki gardan check karke kaha hai ki ye lakshan meningitis (dimagi bukhar) ki taraf ishara karte hain?

**Patient** (simulator): Nahi, abhi tak kisi doctor ne gardan check nahi ki hai. Kya gardan ka akda hona ya rash jaisi koi cheez dekhni chahiye? Mujhe bas itna pata hai ki use na sar dard hai, na gardan akdi hai, na koi rash hai aur na hi wo neend mein lagta hai.

**Bot** (in_progress): Kya aapko bukhar, sar dard aur gardan mein akdan, teeno hain?

**Patient** (simulator): Nahi, bukhar hai par sar dard aur gardan mein akdan nahi hai.

**Bot** (in_progress): Theek hai, aapne bataya ki bete ko bukhar hai par sar dard aur gardan ki akdan nahi hai. Ab kripya bataiye ki bete ko koi purani bimari hai ya wo koi dawai regularly leta hai, aur kya use kisi dawai, khane ya kisi aur cheez se allergy hai?

**Patient** (simulator): Nahi, usko koi purani bimari nahi hai aur koi dawai bhi regularly nahi leta. Allergy bhi nahi hai.

**Bot** (in_progress): Bukhar kitni der tak rehta hai, kya wo lagatar rehta hai ya aata-jaata hai? Aur kya aur koi baat hai jo aap chahte hain ki doctor visit se pehle jaane?

**Patient** (simulator): Bukhar lagatar hai, kal se aise hi chal raha hai, beech mein thoda kam hota hai aur phir aa jata hai. Aur kuch khaas nahi hai, bas ye hi batana tha.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Flags: RF06_MENINGITIS partial=True turn=2 by=rules on 'fever'

Final history:

```json
{
  "age": 5,
  "chief_complaint": "bete ko kal se halka bukhar hai",
  "onset": "since yesterday",
  "duration": "constant",
  "location": "not localised",
  "associated_symptoms": [
    "fever comes and goes with lower periods during the day"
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
Patient: SYN-002 | Language: hinglish | Turns: 6

| Field | Value |
|---|---|
| Age | 5 |
| Chief complaint | bete ko kal se halka bukhar hai |
| Onset | since yesterday |
| Duration | constant |
| Location | not localised |
| Other symptoms | fever comes and goes with lower periods during the day |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- RF06_MENINGITIS (Possible meningitis): PARTIAL match on "fever" (turn 2); probe questions asked: 2

Note:
The patient is a 5-year-old boy, and a family member (his parent) was speaking for him.
The parent reports a mild fever since yesterday ("halka bukhar") in their son.
The fever is constant but eases a little during the day before returning; he is still playing and eating, and no specific location was given.
No known conditions, no regular medicines, and no allergies were reported; vaccines not collected.
On safety questions, the parent said he has no headache, no stiff neck, no rash and no sleepiness, and no doctor has examined his neck yet.
```
