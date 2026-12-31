# hi_skin

Session 5d208e98-cb5b-4fbc-94c5-cd37a5339ec8 · status **awaiting_doctor** · turns 4

**Patient** (fixed): हाथों पर खुजली वाले दाने हो गए हैं, एक हफ़्ते से।

**Bot** (in_progress): मुझे खेद है कि आपको एक हफ़्ते से खुजली और दाने परेशान कर रहे हैं। कृपया बताइए आपकी उम्र कितनी है?

**Patient** (simulator): 18 साल

**Bot** (in_progress): मेहरबानी, आपकी उम्र बता दी। क्या आपको कोई लंबे समय से चलने वाली बीमारी है, आप रोज़ कौन-सी दवाइयाँ लेते हैं, और क्या किसी दवा, खाने या किसी और चीज़ से आपको एलर्जी है?

**Patient** (simulator): कोई पुरानी बीमारी नहीं है, कोई दवा भी नहीं लेती। एलर्जी के बारे में मुझे नहीं पता।

**Bot** (in_progress): मेहरबानी बताने के लिए। क्या ये दाने और खुजली हर बार कुछ समय के लिए आते हैं या लगातार बने रहते हैं, और क्या कोई और बात है जो आप डॉक्टर को बताना चाहती हैं?

**Patient** (simulator): लगातार बने हुए हैं, कुछ समय के लिए नहीं आते। और नहीं, और कुछ नहीं बताना।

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
  "allergies": [
    "not known"
  ],
  "vaccinations": null
}
```

Draft summary:

```
Intake summary (draft for doctor review)
Patient: SYN-013 | Language: hi | Turns: 4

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
| Allergies | not known |

Red flags:
- none

Note:
The patient is an 18-year-old who spoke for herself; no family member was speaking for her.
She reports itchy rashes on her hands that started one week ago.
The itching and rash are constant and have not come and gone, and the location is the hands; no other symptoms were reported.
She reports no chronic illnesses and no regular medicines, and she does not know whether she has any allergies; vaccines were not collected.
Nothing else reported.
```
