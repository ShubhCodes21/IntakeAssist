# hi_stomach

Session f9cc5458-cda4-4557-aa5e-5ed91e351e93 · status **awaiting_doctor** · turns 4

**Patient** (fixed): कल रात से पेट में दर्द है और जी मिचला रहा है।

**Bot** (in_progress): मरीज़ की उम्र कितनी है? कृपया बताइए, ताकि डॉक्टर साहब को आपकी जानकारी सही तरीके से मिल सके।

**Patient** (simulator): उम्र 48 साल है।

**Bot** (in_progress): पेट दर्द और जी मिचलाने के बारे में जानकारी के लिए धन्यवाद। कृपया बताइए कि क्या आपको कोई लंबे समय से चली आ रही बीमारी है (जैसे डायबिटीज़ या हाई बीपी), आप रोज़ाना कौन-सी दवाइयाँ लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, और मैं कोई दवा नियमित रूप से नहीं लेती। पेनिसिलिन से एलर्जी है।

**Bot** (in_progress): दर्द कितनी देर तक रहता है, हर बार या लगातार बना रहता है, यह बताइए। और क्या आप डॉक्टर साहब को कुछ और बताना चाहती हैं?

**Patient** (simulator): मुझे लगातार दर्द है, बीच में कम-ज़्यादा होता है पर जाता नहीं। और नहीं, और कुछ नहीं बताना है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 48,
  "chief_complaint": "पेट में दर्द है और जी मिचला रहा है",
  "onset": "last night",
  "duration": "constant",
  "location": "abdomen",
  "associated_symptoms": [
    "nausea"
  ],
  "conditions": [],
  "medications": [],
  "allergies": [
    "penicillin"
  ],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-010 | Language: hi | Turns: 4

| Field | Value |
|---|---|
| Age | 48 |
| Chief complaint | पेट में दर्द है और जी मिचला रहा है |
| Onset | last night |
| Duration | constant |
| Location | abdomen |
| Other symptoms | nausea |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | penicillin |

Red flags:
- none

Note:
The patient is a 48-year-old woman who spoke for herself.
She reports stomach pain and nausea that began last night.
The pain is in the abdomen and constant, varying in intensity but never going away; nausea is the only other symptom reported.
She reports no long-term conditions and no regular medicines, and she is allergic to penicillin; vaccines not collected.
Nothing else reported.
```
