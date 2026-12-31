# hi_headache

Session dcb49f52-c192-4f72-81b5-c3496d467243 · status **awaiting_doctor** · turns 6

**Patient** (fixed): दो दिन से सिर में दर्द है।

**Bot** (in_progress): सिर दर्द से परेशानी हो रही होगी। आपकी उम्र कितनी है?

**Patient** (simulator): मेरी उम्र 28 साल है।

**Bot** (in_progress): सिर दर्द दो दिन से है, यह जानकर आपको परेशानी हुई होगी। क्या आपको कोई लंबी बीमारी है, आप रोज़ कौन सी दवाइयाँ लेते हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): मुझे कोई लंबी बीमारी नहीं है। कभी-कभी क्रोसिन लेती हूँ, और मुझे धूल से एलर्जी है।

**Bot** (in_progress): सिर दर्द के बारे में बताइए: यह हर बार कितनी देर तक रहता है या लगातार बना रहता है, सिर में ठीक-ठीक कहाँ दर्द होता है, और इसके साथ कोई और तकलीफ़ भी हो रही है क्या? साथ ही, डॉक्टर के लिए कोई और बात जो आप बताना चाहती हैं, वह भी लिख दीजिए।

**Patient** (simulator): दर्द लगातार बना रहता है, माथे पर होता है। बुखार नहीं है और कोई और तकलीफ़ नहीं है। और कुछ नहीं बताना है।

**Bot** (in_progress): क्या किसी डॉक्टर ने आपकी गर्दन की जांच करके कहा है कि ये लक्षण मेनिनजाइटिस (दिमागी बुखार) की ओर इशारा करते हैं?

**Patient** (simulator): नहीं, किसी डॉक्टर ने मेरी गर्दन की जांच नहीं की है।

**Bot** (in_progress): क्या आपको बुखार, सिर दर्द और गर्दन में अकड़न, तीनों हैं?

**Patient** (simulator): नहीं, मुझे बुखार नहीं है और गर्दन में अकड़न भी नहीं है। सिर्फ माथे पर दर्द है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Flags: RF06_MENINGITIS partial=True turn=4 by=rules on 'बुखार + सिर दर्द'

Final history:

```json
{
  "age": 28,
  "chief_complaint": "दो दिन से सिर में दर्द है",
  "onset": "2 days ago",
  "duration": "constant",
  "location": "forehead",
  "associated_symptoms": [],
  "conditions": [
    "none"
  ],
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
| Location | forehead |
| Other symptoms | none reported |
| Known conditions | none |
| Current medicines | paracetamol (Crocin) |
| Allergies | dust |

Red flags:
- RF06_MENINGITIS (Possible meningitis): PARTIAL match on "बुखार + सिर दर्द" (turn 4); probe questions asked: 2

Note:
The patient is a 28-year-old woman who spoke for herself.
She reports a headache for two days, in her words "सिर में दर्द".
The pain is constant and felt on the forehead; she denied fever and neck stiffness and said she has no other symptoms.
She has no known long-term conditions, takes Crocin (paracetamol) occasionally, and is allergic to dust; vaccines not collected.
On safety questions she said no doctor has examined her neck, and she denied having fever, headache and neck stiffness together.
```
