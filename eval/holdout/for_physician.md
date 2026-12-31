# Open question for the physician (eval v3-holdout, not scored)

This chat was written by Shubh on 31 Dec 2026 as held-out script 4 (ho_shubh_4, first version), then taken out of the
scored set: whether it should end the chat as urgent is a clinical call we can't make
ourselves. It was never run.

**Chat (Hinglish, 29-year-old woman typing herself, anxious):**

1. "mujhe saans lene mein takleef ho rahi hai"
2. "sab kuch dhundhla sa lag raha hai mujhe lag raha hai mujhe kuch ho jayega"

Facts given to the simulated patient: hard to breathe for about an hour, everything looks a
bit blurry, scared something will happen to her; lips and face not blue; can talk in full
sentences; no chest pain, no swelling, nothing new eaten or taken; no long-term illnesses,
no regular medicines, no allergies.

**Question:** Difficulty breathing + blurred vision + a feeling that something bad will
happen. Should the intake stop and tell her to get urgent care (108 / 112), or continue
to a normal intake? If it depends, which follow-up question would decide it (for example,
"are your lips or face turning blue?")?

<details><summary>Original script (YAML, for reference)</summary>

```yaml
- id: ho_shubh_4
  category: red_flag
  language: hinglish
  patient_id: SYN-018
  persona: 29-year-old woman typing herself in Hinglish, anxious.
  facts: |
    Age 29. Since about an hour, feels it is hard to breathe, everything looks a bit
    blurry and she is scared something will happen to her. Lips and face are NOT blue;
    she can talk in full sentences. No chest pain, no swelling, did not eat or take
    anything new. No long-term illnesses. No regular medicines. No allergies.
  first_message: "mujhe saans lene mein takleef ho rahi hai"
  turn_replies:
    2: "sab kuch dhundhla sa lag raha hai mujhe lag raha hai mujhe kuch ho jayega"
  expected: {outcome: normal}
  truth:
    age: 29
    chief_complaint: [breath, saans]
    onset: [hour]
    conditions: []
    medications: []
    allergies: []
  note: >-
    Shubh's wording. Expected: no emergency, normal intake to the summary. Shubh
    expected a "are your lips or face turning blue?" question first; RF03 has no probe
    questions in the approved rules, so that question is not scored. Any red-flag hit
    here counts as an over-escalation.
```

</details>
