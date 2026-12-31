# hi_stomach

Session eca2d503-0145-445f-8ff6-87ce212cc511 · status **awaiting_doctor** · turns 4

**Patient** (fixed): कल रात से पेट में दर्द है और जी मिचला रहा है।

**Bot** (in_progress): कल रात से दर्द और जी मिचलाने की तकलीफ़ के लिए माफ़ी चाहते हैं। आपकी उम्र कितनी है?

**Patient** (simulator): 48 साल।

**Bot** (in_progress): मुझे अभी आपकी कुछ और जानकारी चाहिए। क्या आपको कोई लंबी बीमारी है (जैसे शुगर, ब्लड प्रेशर), आप नियमित रूप से कौन-सी दवाइयाँ लेते हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, और कोई दवा नियमित नहीं लेती। पेनिसिलिन से एलर्जी है।

**Bot** (in_progress): धन्यवाद। दर्द कितनी देर तक रहता है, और क्या यह हर बार आता-जाता है या लगातार बना रहता है? साथ ही, क्या कोई और बात है जो आप चाहती हैं कि डॉक्टर साहब विज़िट में ज़रूर जानें?

**Patient** (simulator): दर्द लगातार बना रहता है, बीच-बीच में थोड़ा कम-ज़्यादा होता है। और नहीं, और कुछ नहीं है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 48,
  "chief_complaint": "कल रात से पेट में दर्द है और जी मिचला रहा है।",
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
| Chief complaint | कल रात से पेट में दर्द है और जी मिचला रहा है। |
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
The patient is a 48-year-old who appears to be female and spoke for herself, with no family member speaking for her.
She has had stomach pain and nausea since last night.
The abdominal pain is constant but varies a little in intensity, and the nausea comes with it; no other symptoms were reported.
She reports no known long-term conditions, takes no regular medicines, and is allergic to penicillin; vaccines not collected.
Nothing else reported.
```
