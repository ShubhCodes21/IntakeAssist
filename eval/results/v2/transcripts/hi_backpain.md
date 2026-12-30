# hi_backpain

Session 36dc921f-750a-4310-9c00-ed1bf8a171ae · status **awaiting_doctor** · turns 4

**Patient** (fixed): कमर में दर्द है तीन दिन से।

**Bot** (in_progress): आप कितने साल के हैं? (यदि किसी और की ओर से लिख रहे हैं, तो मरीज़ की उम्र बताइए।)

**Patient** (simulator): उन्नीस साल।

**Bot** (in_progress): नमस्ते, आपने बताया कि कमर में तीन दिन से दर्द है। क्या आपको पहले से कोई लंबे समय की बीमारी है, आप नियमित रूप से कौन सी दवाइयाँ ले रहे हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, कोई दवा भी नहीं लेता, और किसी चीज़ से एलर्जी नहीं है।

**Bot** (in_progress): धन्यवाद। क्या यह दर्द हर बार कितनी देर तक रहता है, या लगातार बना रहता है? साथ ही, कमर दर्द के अलावा कोई और तकलीफ़ हो रही है, और क्या आप डॉक्टर को कुछ और बताना चाहते हैं?

**Patient** (simulator): दर्द लगातार बना रहता है, आराम से थोड़ा कम होता है। पैरों में कोई दिक्कत नहीं है, और कुछ और बताने को नहीं है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 19,
  "chief_complaint": "कमर में दर्द है तीन दिन से",
  "onset": "3 days ago",
  "duration": "constant",
  "location": "back",
  "associated_symptoms": null,
  "conditions": [],
  "medications": [],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-007 | Language: hi | Turns: 4

| Field | Value |
|---|---|
| Age | 19 |
| Chief complaint | कमर में दर्द है तीन दिन से |
| Onset | 3 days ago |
| Duration | constant |
| Location | back |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is 19 years old and appears to be speaking for themselves.
Main complaint is back pain ("कमर में दर्द") that started 3 days ago.
The pain is constant and eases a little with rest; the patient said there is no problem in the legs, and no other symptoms were reported.
No chronic conditions, no regular medicines and no allergies were reported; vaccines not collected.
Nothing else reported.
```
