# hi_stomach

Session 71b295eb-cca3-499f-bcef-e2ef6766a0ae · status **awaiting_doctor** · turns 4

**Patient** (fixed): कल रात से पेट में दर्द है और जी मिचला रहा है।

**Bot** (in_progress): मुझे बताने के लिए धन्यवाद। कृपया अपनी उम्र बताइए, या यदि आप किसी और के लिए लिख रहे हैं तो उस व्यक्ति की उम्र बताइए।

**Patient** (simulator): मेरी उम्र 48 साल है।

**Bot** (in_progress): मुझे उम्र बताने के लिए धन्यवाद। क्या आपको कोई लंबी बीमारी है (जैसे शुगर या ब्लड प्रेशर), आप नियमित रूप से कौन सी दवाइयाँ लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, कोई दवा नियमित नहीं लेती हूँ। पेनिसिलिन से एलर्जी है।

**Bot** (in_progress): मुझे ये जानकारी देने के लिए धन्यवाद। क्या दर्द लगातार रहता है या बीच-बीच में आता है, और हर बार कितनी देर तक रहता है? साथ ही, पेट में दर्द ठीक-ठीक कहाँ महसूस होता है, और क्या आप डॉक्टर को कुछ और बताना चाहती हैं?

**Patient** (simulator): दर्द लगातार रहता है, बीच-बीच में तेज़ हो जाता है। ऊपर पेट के बीच में और थोड़ा दाईं तरफ़ ज़्यादा महसूस होता है। और कुछ नहीं बताना है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 48,
  "chief_complaint": "कल रात से पेट में दर्द है और जी मिचला रहा है",
  "onset": "last night",
  "duration": "constant",
  "location": "upper abdomen, middle and slightly right side",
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
| Chief complaint | कल रात से पेट में दर्द है और जी मिचला रहा है |
| Onset | last night |
| Duration | constant |
| Location | upper abdomen, middle and slightly right side |
| Other symptoms | nausea |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | penicillin |

Red flags:
- none

Note:
The patient is a 48-year-old woman who spoke for herself.
She reports stomach pain and nausea since last night.
The pain is constant and sometimes becomes sharper, felt in the upper middle abdomen and slightly more on the right side, along with nausea.
She reports no known long-term conditions, takes no regular medicines, and is allergic to penicillin; vaccines not collected.
Nothing else reported.
```
