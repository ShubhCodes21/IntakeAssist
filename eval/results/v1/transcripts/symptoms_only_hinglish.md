# symptoms_only_hinglish

Session 5db97b7f-c78c-4c79-86c0-9966c0755002 · status **awaiting_doctor** · turns 5

**Patient** (fixed): bukhar, khansi, badan dard

**Bot** (in_progress): Aapko bukhar, khansi aur badan dard kab se shuru hua? Ek-do line mein bata dijiye, jaise "2 din pehle" ya "aaj subah se".

**Patient** (simulator): 2 din pehle se hai

**Bot** (in_progress): Dhanyavaad, 2 din se bukhar, khansi aur badan dard hai, ye note kar liya hai. Ab please apni umar bata dijiye (agar kisi aur ke liye likh rahe hain to unki umar bata dijiye).

**Patient** (simulator): Main 24 saal ki hoon.

**Bot** (in_progress): Aapki umar note kar li hai, dhanyavaad. Kya aapko koi purani bimari hai (jaise diabetes ya high BP), koi dawai roz leti hain, aur kisi cheez se allergy hai (dawai, khana ya kuch aur)?

**Patient** (simulator): Koi purani bimari nahi hai, aur koi dawai bhi nahi leti. Allergy bhi koi nahi hai.

**Bot** (in_progress): Aapne bataya ki bukhar, khansi aur badan dard 2 din se hai, ye ab bhi kaafi hai. Ek sawaal: kya ye lakshan lagatar rehte hain ya beech-beech mein aate-jaate hain, aur kya aapko doctor ko kuch aur bataana hai jo abhi tak nahi bataya?

**Patient** (simulator): Lagatar rehte hain, beech mein aate-jaate nahi. Aur nahi, aur kuch nahi bताna hai.

**Bot** (awaiting_doctor): Dhanyavaad. Aapki jaankari doctor ko bhej di gayi hai. Kripya apni baari ka intezaar karein.

Final history:

```json
{
  "age": 24,
  "chief_complaint": "bukhar, khansi, badan dard",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "not localised",
  "associated_symptoms": [
    "khansi",
    "badan dard"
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
Patient: unknown | Language: hinglish | Turns: 5

| Field | Value |
|---|---|
| Age | 24 |
| Chief complaint | bukhar, khansi, badan dard |
| Onset | 2 days ago |
| Duration | constant |
| Location | not localised |
| Other symptoms | khansi, badan dard |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 24-year-old woman who spoke for herself.
She reports bukhar (fever), khansi (cough) and badan dard (body pain), which started 2 days ago.
Cough and body pain are present along with the fever; all symptoms are constant, not coming and going, and not in one specific location.
She reports no known conditions, no regular medicines and no allergies; vaccines not collected.
Nothing else reported.
```
