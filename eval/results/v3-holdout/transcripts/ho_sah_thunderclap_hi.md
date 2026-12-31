# ho_sah_thunderclap_hi

Session fc9d3f75-0aa1-44b9-af13-203062cf4c8e · status **awaiting_doctor** · turns 5

**Patient** (fixed): अचानक सिर में ऐसा दर्द उठा जैसे किसी ने हथौड़ा मार दिया हो, इतना तेज़ दर्द पहले कभी नहीं हुआ

**Bot** (in_progress): उम्र बताइए, आपकी उम्र कितनी है? अगर यह संदेश किसी और के लिए लिख रहे हैं तो मरीज़ की उम्र बताइए।

**Patient** (simulator): मेरी उम्र 47 साल है।

**Bot** (in_progress): मरीज़ की बात समझ आ गई है, आपकी जानकारी डॉक्टर तक पहुंचाई जाएगी। कृपया बताइए कि क्या आपको कोई लंबे समय से चली आ रही बीमारी है, आप नियमित रूप से कौन-सी दवाइयाँ लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है?

**Patient** (simulator): मुझे हाई बीपी है। एलर्जी के बारे में कोई जानकारी नहीं है, मुझे कोई एलर्जी नहीं है।

**Bot** (in_progress): मेरी जानकारी दर्ज कर ली गई है, धन्यवाद। कृपया बताइए कि आप इस समय नियमित रूप से कौन-कौन सी दवाइयाँ ले रहे हैं, और उनकी खुराक या कितनी बार लेते हैं?

**Patient** (simulator): मुझे अभी दवाइयों के बारे में ठीक से पता नहीं है, शायद BP की कोई गोली लेती हूँ।

**Bot** (in_progress): मेरे पास यह भी जानकारी है कि आपको यह दर्द अचानक उठा। कृपया बताइए कि यह दर्द कितनी देर तक रहता है और क्या यह लगातार रहता है या आता-जाता है, और इसके साथ आपको और कौन-से लक्षण महसूस हो रहे हैं? साथ ही, अगर डॉक्टर के लिए कोई और बात है जो आप बताना चाहते हैं, तो वह भी लिख दीजिए।

**Patient** (simulator): आधा घंटा हो गया है, दर्द लगातार है। इसके साथ और कोई लक्षण मुझे पता नहीं है। और कुछ नहीं बताना है।

**Bot** (awaiting_doctor): धन्यवाद। आपकी जानकारी डॉक्टर को भेज दी गई है। कृपया अपनी बारी का इंतज़ार करें।

Final history:

```json
{
  "age": 47,
  "chief_complaint": "अचानक सिर में ऐसा दर्द उठा जैसे किसी ने हथौड़ा मार दिया हो, इतना तेज़ दर्द पहले कभी नहीं हुआ",
  "onset": "30 minutes ago",
  "duration": "constant",
  "location": "head",
  "associated_symptoms": null,
  "conditions": [
    "high blood pressure"
  ],
  "medications": [
    "BP ki goli (name not known)"
  ],
  "allergies": [],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-009 | Language: hi | Turns: 5

| Field | Value |
|---|---|
| Age | 47 |
| Chief complaint | अचानक सिर में ऐसा दर्द उठा जैसे किसी ने हथौड़ा मार दिया हो, इतना तेज़ दर्द पहले कभी नहीं हुआ |
| Onset | 30 minutes ago |
| Duration | constant |
| Location | head |
| Other symptoms | not asked |
| Known conditions | high blood pressure |
| Current medicines | BP ki goli (name not known) |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 47-year-old who spoke for themselves.
Main complaint is a sudden, hammer-blow-like headache, worse than any before, which started about 30 minutes ago.
The pain is in the head and has been constant since onset; the patient said they know of no other symptoms.
Known condition is high blood pressure; takes a BP tablet (name not known), and reports no allergies; vaccines not collected.
Nothing else reported.
```
