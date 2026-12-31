# v4_02_mild_headache_hi

Session fe1cfd8f-3120-40cd-b3bd-37832405af49 · status **awaiting_doctor** · turns 4

**Patient** (fixed): दो दिन से सिर में हल्का दर्द है, शायद नींद पूरी नहीं हुई

**Bot** (in_progress): मैं आपकी मदद के लिए यहाँ हूँ। कृपया बताएं आपकी उम्र कितनी है?

**Patient** (simulator): मेरी उम्र 31 साल है।

**Bot** (in_progress): मेरे पास आपकी पिछली जानकारी देखने का विकल्प है, पर सीधे पूछना बेहतर होगा। क्या आपको कोई लंबी अवधि की बीमारी है, जैसे शुगर या बीपी, और क्या आप कोई दवा नियमित रूप से लेते हैं? साथ ही, क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): मुझे कोई लंबी अवधि की बीमारी नहीं है, जैसे शुगर या बीपी। कोई दवा नियमित रूप से नहीं लेती और मुझे किसी चीज़ से एलर्जी भी नहीं है।

**Bot** (in_progress): धन्यवाद। क्या सिर का दर्द लगातार रहता है या बीच-बीच में आता है, और हर बार कितनी देर तक रहता है? साथ ही, सिर दर्द के अलावा कोई और तकलीफ़ या लक्षण महसूस हो रहा है तो बताइए, और डॉक्टर के लिए कोई और बात हो तो वह भी बता दीजिए।

**Patient** (simulator): दर्द बीच-बीच में आता है, कभी कम होता है तो कभी थोड़ी देर के लिए बढ़ जाता है। कोई और तकलीफ़ नहीं है, बस सिर में हल्का दर्द है, और कुछ और नहीं बताना है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 31,
  "chief_complaint": "सिर में हल्का दर्द है, शायद नींद पूरी नहीं हुई",
  "onset": "2 days ago",
  "duration": "intermittent, comes and goes, sometimes lessens and sometimes increases for a while",
  "location": "head",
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
Patient: SYN-006 | Language: hi | Turns: 4

| Field | Value |
|---|---|
| Age | 31 |
| Chief complaint | सिर में हल्का दर्द है, शायद नींद पूरी नहीं हुई |
| Onset | 2 days ago |
| Duration | intermittent, comes and goes, sometimes lessens and sometimes increases for a while |
| Location | head |
| Other symptoms | not asked |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 31-year-old who spoke for themselves.
They report a mild headache for 2 days, and they think they may not have slept enough.
The pain is in the head and comes and goes, sometimes easing and sometimes getting worse for a short while; they reported no other symptoms.
They have no long-term conditions such as sugar or BP, take no regular medicines, and have no allergies; vaccines were not collected.
Nothing else reported.
```
