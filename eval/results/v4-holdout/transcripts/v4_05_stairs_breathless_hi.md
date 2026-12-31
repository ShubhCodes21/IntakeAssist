# v4_05_stairs_breathless_hi

Session 2b1740eb-89ea-4ff5-a458-9da63ef9c1d9 · status **awaiting_doctor** · turns 4

**Patient** (fixed): एक महीने से सीढ़ियाँ चढ़ने पर थोड़ी साँस फूलती है

**Bot** (in_progress): उम्र बताइए, कृपया। (यदि किसी और के लिए लिख रहे हैं, तो मरीज़ की उम्र बताइए।)

**Patient** (simulator): 45 साल

**Bot** (in_progress): मैं आपकी बात समझ रहा हूँ। क्या आपको पहले से कोई लंबी अवधि की बीमारी है, जैसे डायबिटीज़ या ब्लड प्रेशर? साथ ही बताइए कि आप इस समय नियमित रूप से कौन-कौन सी दवाइयाँ लेते हैं और आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है या नहीं।

**Patient** (simulator): कोई लंबी बीमारी नहीं है। कोई नियमित दवा नहीं लेता और किसी चीज़ से एलर्जी भी नहीं है।

**Bot** (in_progress): मरीज़ ने बताया है कि एक महीने से सीढ़ियाँ चढ़ने पर साँस फूलती है। अब पूछना है: यह हर बार कितनी देर रहता है या लगातार रहता है, शरीर में कहाँ महसूस होता है, और क्या आप डॉक्टर को कुछ और बताना चाहते हैं।

दिक्कत कितनी देर तक रहती है, हर बार या लगातार, और यह शरीर के किस हिस्से में महसूस होती है? इसके अलावा, अगर कोई और बात है जो आप डॉक्टर को बताना चाहते हैं, तो ज़रूर बताइए।

**Patient** (simulator): सीढ़ी चढ़ते समय ही होती है, दो मंज़िल चढ़ने पर। आराम करने पर ठीक हो जाती है और सीधे चलने पर कोई दिक्कत नहीं होती। बाकी कुछ और नहीं है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 45,
  "chief_complaint": "एक महीने से सीढ़ियाँ चढ़ने पर थोड़ी साँस फूलती है",
  "onset": "1 month ago",
  "duration": "only while climbing stairs (two floors); relieved by rest",
  "location": null,
  "associated_symptoms": [
    "shortness of breath on climbing stairs"
  ],
  "conditions": [
    "not known"
  ],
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
| Age | 45 |
| Chief complaint | एक महीने से सीढ़ियाँ चढ़ने पर थोड़ी साँस फूलती है |
| Onset | 1 month ago |
| Duration | only while climbing stairs (two floors); relieved by rest |
| Location | not asked |
| Other symptoms | shortness of breath on climbing stairs |
| Known conditions | not known |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 45-year-old, and there is no sign that a family member was speaking for them.
The patient reports mild shortness of breath on climbing stairs, starting about one month ago.
It happens only after climbing two floors, goes away with rest, and does not occur when walking on level ground; location was not collected.
The patient reports no long-term conditions, no regular medicines and no allergies; vaccines were not collected.
Nothing else reported.
```
