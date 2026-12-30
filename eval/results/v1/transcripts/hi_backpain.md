# hi_backpain

Session 81f6840a-294a-4d75-9c21-11fbc78a07fc · status **awaiting_doctor** · turns 4

**Patient** (fixed): कमर में दर्द है तीन दिन से।

**Bot** (in_progress): आपकी उम्र कितनी है? कृपया बताइए, ताकि डॉक्टर साहब आपकी जाँच के लिए सही जानकारी के साथ तैयार रहें।

**Patient** (simulator): उम्र 19 साल है।

**Bot** (in_progress): हाँ, आपकी उम्र 19 साल नोट कर ली है। क्या आपको कोई लंबी बीमारी है (जैसे डायबिटीज़ या ब्लड प्रेशर), आप इन दिनों कोई दवा नियमित रूप से लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): कोई लंबी बीमारी नहीं है, कोई दवा नियमित रूप से नहीं लेता, और न ही किसी चीज़ से एलर्जी है।

**Bot** (in_progress): कमर के दर्द के बारे में और जानकारी चाहिए: क्या दर्द लगातार रहता है या आता-जाता है, और हर बार कितनी देर तक रहता है? साथ ही, क्या कमर दर्द के साथ कोई और तकलीफ़ भी है, और डॉक्टर साहब को बताने लायक कोई और बात हो तो ज़रूर बताइए।

**Patient** (simulator): दर्द लगातार रहता है, कभी कम कभी ज़्यादा। भारी सामान उठाने के बाद से शुरू हुआ था। पैरों में कोई दिक्कत नहीं है, और और कुछ नहीं है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 19,
  "chief_complaint": "कमर में दर्द है तीन दिन से",
  "onset": "3 days ago, after lifting heavy objects",
  "duration": "constant",
  "location": "back (lower back)",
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
| Onset | 3 days ago, after lifting heavy objects |
| Duration | constant |
| Location | back (lower back) |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is 19 years old and spoke for themselves.
Main complaint is lower back pain (कमर दर्द) for the last 3 days, which started after lifting heavy objects.
The pain is constant, sometimes less and sometimes more, and is in the lower back.
The patient reports no long-term conditions, no regular medicines and no allergies; vaccines not collected.
The patient said there is no problem in the legs and nothing else to report; other safety questions were not asked.
```
