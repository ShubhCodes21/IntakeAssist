# hi_skin

Session bda4692c-46a5-437a-a6cc-2ddf7fa11ceb · status **awaiting_doctor** · turns 5

**Patient** (fixed): हाथों पर खुजली वाले दाने हो गए हैं, एक हफ़्ते से।

**Bot** (in_progress): उम्र बताने के लिए धन्यवाद। आपकी उम्र कितनी है? अगर आप किसी और के लिए लिख रहे हैं, तो मरीज़ की उम्र बताइए।

**Patient** (simulator): उम्र 18 साल है।

**Bot** (in_progress): याद रखने के लिए एक-दो पल दें: क्या आपको कोई लंबे समय की बीमारी है (जैसे शुगर या बीपी), आप इस समय नियमित रूप से कौन सी दवाइयाँ लेते हैं, और क्या आपको किसी दवा, खाने या किसी और चीज़ से एलर्जी है? कृपया ये सब बताइए।

**Patient** (simulator): कोई पुरानी बीमारी नहीं है। कोई दवा भी नहीं लेती। एलर्जी के बारे में मुझे नहीं पता।

**Bot** (in_progress): मेरी पिछली बातचीत में जो जानकारी मिली है उसके लिए धन्यवाद। क्या आपको कभी किसी दवा, खाने या किसी और चीज़ से कोई परेशानी या दाने जैसी प्रतिक्रिया हुई है? अगर आपको याद न हो तो वह भी बता दीजिए।

**Patient** (simulator): नहीं, मुझे याद नहीं कि कभी ऐसा हुआ हो।

**Bot** (in_progress): हाथों के दानों के बारे में बताने के लिए धन्यवाद। क्या ये दाने और खुजली हर बार कुछ समय के लिए आते हैं, या लगातार बने रहते हैं, और क्या आप डॉक्टर के लिए कोई और बात बताना चाहेंगे?

**Patient** (simulator): लगातार बने रहते हैं, कम-ज़्यादा होते हैं। और नहीं, और कुछ नहीं बताना है।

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
    "itching"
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
Patient: SYN-013 | Language: hi | Turns: 5

| Field | Value |
|---|---|
| Age | 18 |
| Chief complaint | हाथों पर खुजली वाले दाने हो गए हैं |
| Onset | 1 week ago |
| Duration | constant |
| Location | hands |
| Other symptoms | itching |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is an 18-year-old female who spoke for herself (no family member answering).
She reports itchy bumps on her hands that started about one week ago.
The itching and bumps are constant but vary in intensity, and no other symptoms were reported.
She has no known long-term conditions and takes no regular medicines; she does not know of any allergies and recalls no past reaction to a medicine, food or other substance; vaccines not collected.
Nothing else reported.
```
