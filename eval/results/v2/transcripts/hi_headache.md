# hi_headache

Session 3ace3b90-40fd-4c39-aa35-87e4a5a0a41a · status **awaiting_doctor** · turns 4

**Patient** (fixed): दो दिन से सिर में दर्द है।

**Bot** (in_progress): उसके लिए धन्यवाद। आपकी उम्र कितनी है? अगर आप किसी और के लिए लिख रहे हैं, तो मरीज़ की उम्र बताएं।

**Patient** (simulator): मेरी उम्र 28 साल है।

**Bot** (in_progress): मेरी उम्र 28 साल है, धन्यवाद। क्या आपको पहले से कोई लंबी अवधि की बीमारी है, आप रोज़ाना कौन सी दवाइयाँ लेते हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): मुझे कोई पुरानी बीमारी नहीं है। कभी-कभी क्रोसिन लेती हूँ, और धूल से एलर्जी है।

**Bot** (in_progress): दो दिन से सिर दर्द के बारे में बताने के लिए धन्यवाद। क्या यह दर्द लगातार रहता है या आता-जाता है, और हर बार कितनी देर तक रहता है? साथ ही, सिर दर्द के साथ कोई और तकलीफ़ हो रही है तो बताएं, और डॉक्टर के लिए कोई और बात जो आप बताना चाहती हैं, वह भी लिख सकती हैं।

**Patient** (simulator): लगातार रहता है, कम-ज़्यादा होता रहता है। बाकी कोई और तकलीफ़ नहीं है, और कुछ और नहीं बताना है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 28,
  "chief_complaint": "दो दिन से सिर में दर्द है",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "head",
  "associated_symptoms": null,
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
Patient: SYN-005 | Language: hi | Turns: 4

| Field | Value |
|---|---|
| Age | 28 |
| Chief complaint | दो दिन से सिर में दर्द है |
| Onset | 2 days ago |
| Duration | constant |
| Location | head |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | paracetamol (Crocin) |
| Allergies | dust |

Red flags:
- none

Note:
The patient is a 28-year-old woman who spoke for herself.
She reports a headache for the past 2 days.
The headache is constant but varies in intensity, located in the head; she reports no other symptoms.
She has no known long-term conditions, takes Crocin (paracetamol) occasionally, and is allergic to dust; vaccines not collected.
Nothing else reported.
```
