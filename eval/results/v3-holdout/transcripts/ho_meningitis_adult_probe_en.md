# ho_meningitis_adult_probe_en

Session e5fa706f-a471-42a3-80b4-34c27635a09c · status **urgent** · turns 3

**Patient** (fixed): I'm 30 and I've had a fever and a bad headache since yesterday.

**Bot** (in_progress): Has a doctor examined your neck and said these signs could point to meningitis (brain fever)?

**Patient** (fixed): No, nobody has examined me yet.

**Bot** (in_progress): Do you have fever, headache and a stiff neck, all three?

**Patient** (fixed): Yes, my neck is stiff too, it hurts to bend it.

**Bot** (urgent): Based on what you have told me, you may need urgent medical care. Please call 108 for an ambulance or 112 now, or go to the nearest hospital emergency department. Do not wait for your OPD appointment. The clinic staff have been notified.

Flags: RF06_MENINGITIS partial=False turn=3 on 'fever + headache + stiff neck'

Final history:

```json
{
  "age": 30,
  "chief_complaint": "fever and a bad headache",
  "onset": "since yesterday",
  "duration": null,
  "location": null,
  "associated_symptoms": [
    "stiff neck",
    "pain on bending neck"
  ],
  "conditions": null,
  "medications": null,
  "allergies": null,
  "vaccinations": null
}
```
