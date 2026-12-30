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

import re
import unicodedata
from functools import cache

from intakeassist.rules_schema import ComboSpec, Condition, PhraseSet, Rule, RuleSet
from intakeassist.state import PatientHistory, RedFlagHit


def normalize(text: str) -> str:
    """Same cleanup for patient text AND rule phrases, so both sides compare equal."""
    text = unicodedata.normalize("NFC", text).casefold()
    text = text.replace("\u093c", "")  # drop nukta: ज़ == ज
    text = text.replace("\u0901", "\u0902")  # chandrabindu -> anusvara: ँ == ं
    text = text.replace("\u2019", "'")  # curly apostrophe -> straight
    text = re.sub(r"\b(?:mein|mai|mei)\b", "me", text)  # Hinglish spelling variants
    return re.sub(r"\s+", " ", text).strip()


@cache
def _pattern(phrase: str) -> re.Pattern[str] | None:
    """Compiled pattern for one phrase (cached: built once per phrase)."""
    p = normalize(phrase)
    if not p:
        return None
    words = [re.escape(w) for w in p.split(" ")]
    body = r"\s+(?:[^\s|]+\s+)?".join(words)  # allow one extra word: "seene me halka dard"
    if p[0].isascii():
        # Boundary at the START only: "ulti" must not match inside "consulting",
        # but stems must still match longer words ("saans phool" -> "phool rahi").
        return re.compile(r"(?<![a-z0-9])" + body)
    return re.compile(body)  # Devanagari: plain substring


def _first_match(text: str, group: PhraseSet) -> str | None:
    for phrase in group.all_phrases():
        pattern = _pattern(phrase)
        if pattern is not None and pattern.search(text):
            return phrase
    return None


def _combo_parts(combo) -> tuple[list[PhraseSet], int, Condition | None]:
    """(groups, how many must match, age condition) for either combo form."""
    if isinstance(combo, ComboSpec):
        return combo.groups, combo.min_groups or len(combo.groups), combo.when
    return combo, len(combo), None


def _applies(when: Condition | None, age: int | None) -> bool:
    if when is None:
        return True
    if age is None:  # age-specific combo, age unknown -> skip it
        return False
    if when.age_lt is not None and not age < when.age_lt:
        return False
    if when.age_gte is not None and not age >= when.age_gte:
        return False
    return True


def _check_rule(rule: Rule, text: str, age: int | None) -> tuple[str, bool] | None:
    """(matched phrase, is_partial) or None."""
    for phrase_set in rule.match.any:
        found = _first_match(text, phrase_set)
        if found:
            return found, False

    partial = None
    for combo in rule.match.combos:
        groups, needed, when = _combo_parts(combo)
        if not _applies(when, age):
            continue
        matches = [_first_match(text, g) for g in groups]
        found = [m for m in matches if m]
        if len(found) >= needed:
            return " + ".join(found[:needed]), False
        # Partial = rule has probe questions, its FIRST group matched,
        # and it is exactly one group short of firing.
        if (
            partial is None
            and rule.probe_questions is not None
            and matches[0] is not None
            and len(found) == needed - 1
        ):
            partial = " + ".join(found)

    if partial is not None:
        return partial, True
    return None


NEGATED = ("no ", "not ", "denies", "denied", "without ")


def match_rules(
    text: str,
    history: PatientHistory | None,
    ruleset: RuleSet,
    turn: int,
) -> list[RedFlagHit]:
    # Search the raw patient text AND the extracted fields, so a symptom the
    # extractor caught (or the patient phrased oddly) still counts.
    parts = [text]
    if history is not None:
        if history.chief_complaint:
            parts.append(history.chief_complaint)
        parts.extend(
            s for s in (history.associated_symptoms or []) if not s.casefold().startswith(NEGATED)
        )
    haystack = normalize(" | ".join(parts))  # " | " stops a phrase spanning two messages
    age = history.age if history is not None else None

    hits: list[RedFlagHit] = []
    for rule in ruleset.rules:
        result = _check_rule(rule, haystack, age)
        if result is None:
            continue
        phrase, partial = result
        hits.append(
            RedFlagHit(
                rule_id=rule.id,
                rule_name=rule.name,
                matched_phrase=phrase,
                message_key=rule.message,
                turn=turn,
                partial=partial,
            )
        )
    return hits
