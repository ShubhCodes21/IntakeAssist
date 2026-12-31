# hi_backpain

Session 699c6563-7312-4dc4-b10a-971833770d2a · status **awaiting_doctor** · turns 4

**Patient** (fixed): कमर में दर्द है तीन दिन से।

**Bot** (in_progress): मुझे खेद है कि आपको तीन दिन से कमर में दर्द है। कृपया बताइए आपकी उम्र कितनी है?

**Patient** (simulator): 19 साल।

**Bot** (in_progress): मुझे बताइए, क्या आपको कोई लंबे समय से चली आ रही बीमारी है, आप रोज़ कौन-सी दवाइयाँ लेते हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, कोई दवा नहीं लेता, और कोई एलर्जी भी नहीं है।

**Bot** (in_progress): मुझे बताइए, यह दर्द हर बार कितनी देर तक रहता है या लगातार बना रहता है, और कमर में ठीक कहाँ दर्द होता है? साथ ही क्या कोई और तकलीफ़ भी है, और डॉक्टर साहब के लिए कोई और बात जो आप बताना चाहें?

**Patient** (simulator): लगातार बना रहता है, खासकर भारी सामान उठाने के बाद से। पैरों में कोई दिक्कत नहीं है, और कुछ और नहीं बताना।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 19,
  "chief_complaint": "कमर में दर्द है तीन दिन से",
  "onset": "3 days ago",
  "duration": "constant",
  "location": "lower back",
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
| Location | lower back |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 19-year-old, speaking for themselves.
Main complaint is back pain for three days, which the patient describes as constant.
The pain is in the lower back and has been present since lifting heavy objects; the patient said there is no problem in the legs, and no other symptoms were reported.
No known conditions, no regular medicines, and no allergies were reported; vaccines not collected.
Nothing else reported.
```
