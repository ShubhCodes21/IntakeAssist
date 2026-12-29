"""Red-flag rule engine.

>>> YOURS TO WRITE BY HAND (Shubh). Only the contract is defined here. <<<

Contract
--------
match_rules(text, history, ruleset, turn) -> list[RedFlagHit]

- `text`: all patient messages so far, joined (not just the latest turn), so a combo
  like "fever" on turn 2 + "stiff neck" on turn 4 still fires.
- `history`: the extracted PatientHistory, whose fields (chief_complaint,
  associated_symptoms, ...) you may also match against.
- A rule fires if any phrase from any `match.any` set appears, OR every group of some
  `match.combos` combo has at least one phrase that appears.
- Return one RedFlagHit per rule that fired (not per phrase), with the first phrase
  that matched. A full hit wins over a partial one for the same rule. An empty list
  means no red flag.
- Partial hit (partial=True): ONLY when all three hold for some combo of the rule:
    1. the rule has `probe_questions`;
    2. the combo's FIRST group matched;
    3. the combo is exactly one group short of firing: matched groups ==
       needed - 1, where needed = `min_groups` if set, else the number of groups.
  Otherwise no hit. Partial hits must NOT trigger urgent_exit; they make
  ask_followup ask the probe questions next. Examples: RF01 chest pain alone ->
  partial; RF01 vomiting alone -> nothing (first group not matched); RF06 adult
  fever + headache -> partial.
- A combo may be a ComboSpec object with `min_groups` (fire when at least that many
  groups match) and `when` (age_lt / age_gte, checked against history.age). If the
  age is unknown, a combo with `when` is SKIPPED entirely (neither full nor
  partial). RF06 uses it: under-12s need any 2 of fever / headache / stiff neck;
  adults still need all 3.
- Phrases match at the start of a word, so "ulti" must not match inside
  "consulting", while a stem still matches a longer form ("saans phool" in "saans
  phool rahi").
- Negation is NOT handled: "no chest pain" still matches "chest pain" (the safe
  default for recall; tests/test_rule_engine.py documents it).
- Must be pure Python and deterministic: no LLM calls, no I/O.

Things to decide (and be ready to explain in the interview):
- Normalisation: lowercase, Unicode NFC for Devanagari, collapse whitespace,
  Hinglish variants (me/mein/mai).
- Substring vs word-boundary matching. Watch for "ulti" inside other words, and
  matching "accident" alone.
- Negation: "seene me dard nahi hai" / "no chest pain". Ignoring it is the safe
  default for recall, but it costs false positives. Measure both.
- What if the extractor misses a symptom? Matching raw text as well as extracted
  fields covers that.

Suggested tests to write first: one positive per rule in each of en / hi / hinglish,
one combo where only half the groups match (must NOT fire), and a negation case.
"""

from __future__ import annotations

from intakeassist.rules_schema import RuleSet
from intakeassist.state import PatientHistory, RedFlagHit


def match_rules(
    text: str,
    history: PatientHistory | None,
    ruleset: RuleSet,
    turn: int,
) -> list[RedFlagHit]:
    raise NotImplementedError("Rule engine: write this by hand (see module docstring).")
