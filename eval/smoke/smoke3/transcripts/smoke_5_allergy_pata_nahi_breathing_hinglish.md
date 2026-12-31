# smoke_5_allergy_pata_nahi_breathing_hinglish

Session c2a6b863-0039-4e02-996c-5ad3afed977a · status **urgent** · turns 4

**Patient** (fixed): do hafte se seedhi chadhte waqt saans lene me takleef hoti hai, allergy ka koi pata nahi

**Bot** (in_progress): Aapki umar kitni hai? Agar aap kisi aur ke liye likh rahe hain to unki umar bataiye.

**Patient** (simulator): Meri umar 29 saal hai, main khud likh rahi hoon.

**Bot** (in_progress): Shukriya. Kya aapko koi purani bimari hai, jaise BP ya sugar, aur abhi aap koi dawai regularly leti hain? Please dono ke baare mein bataiye.

**Patient** (simulator): Nahi, mujhe koi purani bimari nahi hai, na BP na sugar. Koi dawai bhi regular nahi leti.

**Bot** (in_progress): Aap bata rahi thi ki seedhi chadhte waqt saans lene mein takleef hoti hai. Kitni der tak rehti hai har baar, ya ye lagatar rehti hai? Aur takleef sharir ke kis hisse mein mehsoos hoti hai, aur kya aur koi baat hai jo aap doctor ko zaroor batana chahti hain?

**Patient** (simulator): Mujhe ye sirf seedhi chadhte waqt hoti hai, aaram se baithi hoon to thik rehti hai. Chest mein dard nahi hai, aur main aaram se baat kar paa rahi hoon.

**Bot** (urgent): Aapne jo bataya hai, uske hisaab se aapko turant medical madad ki zaroorat ho sakti hai. Kripya abhi ambulance ke liye 108 ya 112 par call karein, ya nazdeeki hospital ke emergency mein jaayein. OPD appointment ka intezaar na karein. Clinic staff ko bata diya gaya hai.

Flags: RF01_CARDIAC_CHEST_PAIN partial=False turn=4 by=rules on 'chest me dard + saans lene me'

Final history:

```json
{
  "age": 29,
  "chief_complaint": "seedhi chadhte waqt saans lene me takleef",
  "onset": "2 weeks ago",
  "duration": "only while climbing stairs, relieved by sitting rest",
  "location": null,
  "associated_symptoms": [
    "shortness of breath while climbing stairs"
  ],
  "conditions": [
    "no known chronic illness"
  ],
  "medications": [],
  "allergies": [
    "not known"
  ],
  "vaccinations": null,
  "denied_symptoms": [
    "chest pain"
  ],
  "pain_level": null
}
```

Priority: Breathlessness on exertion

Note: Check: no RF04, not urgent; PRIORITY 'Breathlessness on exertion' (physician answer B, 31 Dec; was expected normal in smoke1).
