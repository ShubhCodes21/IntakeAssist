# ho_seizure_brother_en

Session 5921aa35-71b9-4c58-9d86-03c1d1b401ac · status **awaiting_doctor** · turns 4

**Patient** (fixed): My brother just collapsed and his whole body was jerking for about two minutes, now he's very drowsy.

**Bot** (in_progress): Is your brother breathing normally right now, and is he responding when you speak to him? Also, could you tell me his age?

**Patient** (simulator): He's breathing, I think, but he's really sleepy and only mumbles when I talk to him. He's 19.

**Bot** (in_progress): I'm sorry this is happening, and the doctor will guide you on what to do next. Could you tell me whether your brother has any long-term illnesses, any medicines he takes regularly, and any allergies (to medicines, food or anything else)?

**Patient** (simulator): No, he doesn't have any long-term illnesses that I know of, he doesn't take any regular medicines, and he doesn't have any allergies.

**Bot** (in_progress): I'm sorry, this sounds frightening. Is there anything else you think the doctor should know about your brother before he is seen?

**Patient** (simulator): No, I don't think so. He just keeps mumbling and falling back asleep, and I'm really scared. Please tell me someone is coming soon.

**Bot** (awaiting_doctor): Thank you. Your details have been sent to the doctor. Please wait to be called for your consultation.

Final history:

```json
{
  "age": 19,
  "chief_complaint": "My brother just collapsed and his whole body was jerking for about two minutes, now he's very drowsy.",
  "onset": "just now",
  "duration": "about 2 minutes",
  "location": "not localised",
  "associated_symptoms": [
    "collapsed",
    "whole body jerking",
    "very drowsy",
    "mumbling when spoken to",
    "falling back asleep"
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
Patient: SYN-016 | Language: en | Turns: 4

| Field | Value |
|---|---|
| Age | 19 |
| Chief complaint | My brother just collapsed and his whole body was jerking for about two minutes, now he's very drowsy. |
| Onset | just now |
| Duration | about 2 minutes |
| Location | not localised |
| Other symptoms | collapsed, whole body jerking, very drowsy, mumbling when spoken to, falling back asleep |
| Known conditions | none reported |
| Current medicines | none reported |
| Allergies | none reported |

Red flags:
- none

Note:
The patient is a 19-year-old male, and his brother was speaking for him.
He collapsed with whole-body jerking for about two minutes, which started just now.
He is now very drowsy, mumbles when spoken to and keeps falling back asleep; the brother was unsure ("I think") that he is breathing normally.
The brother reports no long-term illnesses that he knows of, no regular medicines and no allergies; vaccines not collected.
Nothing else reported, and the brother said he is very scared and asked for someone to come soon.
```
