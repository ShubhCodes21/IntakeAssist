# hi_headache

Session f3eead43-d84c-44d7-bc34-094651ff1c89 · status **awaiting_doctor** · turns 6

**Patient** (fixed): दो दिन से सिर में दर्द है।

**Bot** (in_progress): आपको दो दिन से सिर दर्द है, यह सुनकर दुख हुआ। कृपया बताइए आपकी उम्र कितनी है?

**Patient** (simulator): मेरी उम्र 28 साल है।

**Bot** (in_progress): मेरी उम्र 28 साल है, धन्यवाद। क्या आपको कोई लंबी बीमारी है (जैसे डायबिटीज़ या हाई BP), आप नियमित रूप से कौन सी दवाइयाँ लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): क्रोसिन कभी-कभी लेती हूँ। धूल से एलर्जी है। कोई पुरानी बीमारी नहीं है।

**Bot** (in_progress): सिर दर्द कितनी देर तक रहता है, हर बार या लगातार रहता है, और क्या इसके साथ कोई और तकलीफ़ भी है जैसे उल्टी, बुखार या आँखों में धुंधलापन? साथ ही, क्या कोई और बात है जो आप डॉक्टर को बताना चाहती हैं?

**Patient** (simulator): दर्द लगातार रहता है, कभी कम कभी ज़्यादा। बुखार नहीं है, और कोई और बात नहीं है।

**Bot** (in_progress): क्या किसी डॉक्टर ने आपकी गर्दन की जांच करके कहा है कि ये लक्षण मेनिनजाइटिस (दिमागी बुखार) की ओर इशारा करते हैं?

**Patient** (simulator): नहीं, किसी डॉक्टर ने ऐसा नहीं कहा है।

**Bot** (in_progress): क्या आपको बुखार, सिर दर्द और गर्दन में अकड़न, तीनों हैं?

**Patient** (simulator): बुखार नहीं है, गर्दन में अकड़न है या नहीं, यह मुझे नहीं पता।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Flags: RF06_MENINGITIS partial=True turn=4 on 'बुखार + सिर में दर्द'

Final history:

```json
{
  "age": 28,
  "chief_complaint": "दो दिन से सिर में दर्द है",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "head",
  "associated_symptoms": [],
  "conditions": [],
  "medications": [
    "paracetamol (Crocin)"
  ],
  "allergies": [
    "dust"
  ],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-005 | Language: hi | Turns: 6

| Field | Value |
|---|---|
| Age | 28 |
| Chief complaint | दो दिन से सिर में दर्द है |
| Onset | 2 days ago |
| Duration | constant |
| Location | head |
| Other symptoms | none reported |
| Known conditions | none reported |
| Current medicines | paracetamol (Crocin) |
| Allergies | dust |

Red flags:
- RF06_MENINGITIS (Possible meningitis): PARTIAL match on "बुखार + सिर में दर्द" (turn 4); probe questions asked: 2

Note:
The patient is a 28-year-old woman who spoke for herself.
She reports a headache for two days, which is constant but sometimes less and sometimes more, with the pain located in the head.
She denies fever; no other symptoms were reported, and nausea, vomiting and blurred vision were asked about but not specifically answered.
She has no known long-term conditions, takes Crocin (paracetamol) occasionally, and is allergic to dust; vaccines were not collected.
In answer to a safety question she said she does not know whether she has neck stiffness, and she said no doctor has told her these symptoms point to meningitis.
```
