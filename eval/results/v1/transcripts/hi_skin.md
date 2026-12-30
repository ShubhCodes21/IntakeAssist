# hi_skin

Session ffeabe74-5d93-4850-840e-562a159eba61 · status **awaiting_doctor** · turns 6

**Patient** (fixed): हाथों पर खुजली वाले दाने हो गए हैं, एक हफ़्ते से।

**Bot** (in_progress): उमर बताइए, कृपया, आप कितने साल के हैं? अगर किसी और के लिए लिख रहे हैं तो उनकी उम्र बताइए।

**Patient** (simulator): 18 साल

**Bot** (in_progress): मेरे पास आपकी जानकारी के लिए धन्यवाद। अब कृपया बताइए कि क्या आपको कोई पुरानी (लंबे समय से चली आ रही) बीमारी है, जैसे डायबिटीज़ या हाई ब्लड प्रेशर, और क्या आप कोई दवा नियमित रूप से लेते हैं? साथ ही, क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): पुरानी बीमारी कोई नहीं है, और कोई दवा भी नहीं लेती। एलर्जी का पता नहीं है।

**Bot** (in_progress): पता चला कि आपको कोई पुरानी बीमारी नहीं है और कोई दवा नहीं लेते। अब कृपया बताइए, क्या आपको किसी दवा, खाने की चीज़ या किसी और चीज़ से कभी एलर्जी या त्वचा पर प्रतिक्रिया हुई है? अगर पहले कभी ऐसा हुआ हो तो वह भी बता दें।

**Patient** (simulator): नहीं, पहले कभी ऐसा कुछ नहीं हुआ। मुझे पता नहीं है कि मुझे किसी चीज़ से एलर्जी है या नहीं।

**Bot** (in_progress): मुझे समझ आ गया कि आपको पक्का पता नहीं है। क्या आपने हाल में कोई नया साबुन, क्रीम, कपड़े, पौधे या कोई नया खाना खाया है, जिसके बाद दाने शुरू हुए हों? इससे डॉक्टर साहब को आगे सही जानकारी मिलेगी।

**Patient** (simulator): नहीं, मैंने कोई नया साबुन या क्रीम नहीं लगाई और कोई नया खाना भी नहीं खाया।

**Bot** (in_progress): हाथों के दाने कितनी देर तक रहते हैं, यानी हर बार कितने समय तक रहते हैं या लगातार बने रहते हैं? और क्या कुछ और है जो आप डॉक्टर साहब को बताना चाहते हैं?

**Patient** (simulator): लगातार बने रहते हैं, कम नहीं होते। और नहीं, कुछ और नहीं है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 18,
  "chief_complaint": "हाथों पर खुजली वाले दाने हो गए हैं",
  "onset": "1 week ago",
  "duration": "constant",
  "location": "hands",
  "associated_symptoms": [
    "itchy rash"
  ],
  "conditions": [],
  "medications": [],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-013 | Language: hi | Turns: 6

| Field | Value |
|---|---|
| Age | 18 |
| Chief complaint | हाथों पर खुजली वाले दाने हो गए हैं |
| Onset | 1 week ago |
| Duration | constant |
| Location | hands |
| Other symptoms | itchy rash |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is 18 years old and appears to have been speaking for themselves.
Main complaint is itchy rash on the hands, started about one week ago.
The rash is on the hands, has been constant and has not eased; no other symptoms were reported.
No known chronic conditions and no regular medicines; allergies are unknown (patient is unsure), vaccines not collected.
Patient reports no new soap, cream or food before the rash began, and no previous skin reactions; nothing else reported.
```
