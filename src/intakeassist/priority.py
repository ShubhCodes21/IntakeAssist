"""Doctor-queue PRIORITY level (Task 15b, physician 31 Dec 2026): a headache in a
patient with known high BP is not an emergency, but the doctor should see it before
routine cases. Decided in code from the structured history, never by an LLM.

Queue order: urgent (pinned) > priority > the rest. Nothing extra is shown to the
patient. The reason text names the facts only, never a suspected diagnosis.
"""

from __future__ import annotations

import re

from intakeassist.rule_engine import normalize
from intakeassist.state import PatientHistory

PRIORITY_LEVEL = "priority"
HEADACHE_HIGH_BP = "Headache with known high BP"
# Plain "BP" as the patient's own condition normally means high BP in India
# (Shubh, 31 Dec 2026). The reason text keeps to the patient's own words.
HEADACHE_BP_PROBLEM = "Headache with known BP problem"
# Physician (31 Dec 2026, answer B): breathlessness ONLY on stairs / climbing / fast
# walking finishes the intake and is PRIORITY for the doctor, not 108/112.
BREATHLESS_ON_EXERTION = "Breathlessness on exertion"
REASON_SEPARATOR = "; "

_HEADACHE = re.compile(
    r"head\s?ache|head pain|pain in (?:my |his |her |the )?head"
    r"|\b(?:sir|sar)\s?(?:me\s|ke\s)?dard|सिर\s?(?:में\s)?दर्द|सर\s?(?:में\s)?दर्द|सिरदर्द"
)
_HIGH_BP = re.compile(
    r"high\s(?:bp|blood pressure)|\bbp\s(?:is\s)?high|hypertension|hypertensive"
    r"|raised\s(?:bp|blood pressure)|elevated\s(?:bp|blood pressure)"
    r"|\bbp\s(?:badha|zyada|jyada)|हाई\s?(?:बीपी|ब्लड प्रेशर)|बीपी\sहाई|उच्च\sरक्तचाप"
)
# "BP", "BP hai", "BP ki problem", "BP ka mareez", "blood pressure problem", "बीपी है".
_PLAIN_BP = re.compile(r"\bbp\b|blood\s?pressure|बीपी|ब्लड\s?प्रेशर|रक्तचाप")
# Extra exclusions for a plain-BP item only: checked-and-fine BP, or a BP medicine.
_NOT_A_BP_PROBLEM = re.compile(
    r"\b(?:fine|ok|okay|theek|thik|sahi|check|checked|tested|kam|hypotension)\b"
    r"|ठीक|सही|जांच|जाँच|कम|सामान्य|नॉर्मल"
    r"|\b(?:medicine|medicines|medication|tablet|tablets|pill|pills|dawai|dawa|goli)\b"
    r"|दवा|दवाई|गोली"
)
# Text is normalize()d first: nukta dropped (सीढ़ी -> सीढी), chandrabindu -> anusvara.
_BREATHLESS = re.compile(r"breath|\bdyspn|\bsaa?ns\b|\bsaa?nse\b|\bdam\s(?:phool|ful)|सांस|दम\sफूल")
_EXERTION = re.compile(
    r"\bstair|\bsteps\b|\bclimb|\buphill|walk(?:ing)?\s(?:fast|quickly|briskly)"
    r"|(?:fast|brisk|quick)\s(?:walk|walking)|\bexert"
    r"|\bs[ie]{1,2}dh[iy]|\bchadh|\bchadt|\bchadn|\bchadhai|\btez\s(?:chal|chalne|chalte)"
    r"|सीढी|सीढि|चढ|तेज\s?चल"
)
_CLAUSE = re.compile(r"[,;.!?|।]")
# An item that denies the sign, is about low / normal BP, or about someone else.
_NOT_THE_PATIENTS = re.compile(
    r"\b(?:no|not|never|without|denies|nahi|nahin)\b|नहीं|\blow\b|\bnormal\b|लो\s?बीपी"
    r"|\b(?:father|mother|brother|sister|family|dad|mom|papa|mummy|maa|bhai|behen|wife"
    r"|husband|son|daughter)\b|पिता|माँ|मां|भाई|बहन"
)


def _has(items: list[str], sign: re.Pattern[str], also_not: re.Pattern[str] | None = None) -> bool:
    for item in items:
        text = normalize(item)
        if not sign.search(text) or _NOT_THE_PATIENTS.search(text):
            continue
        if also_not is None or not also_not.search(text):
            return True
    return False


def _breathless_on_exertion(items: list[str]) -> bool:
    """Breathlessness and stairs / climbing / fast walking in the same clause of one
    item, and that clause neither denies it nor is about someone else."""
    for item in items:
        for clause in _CLAUSE.split(normalize(item)):
            if (
                _BREATHLESS.search(clause)
                and _EXERTION.search(clause)
                and not _NOT_THE_PATIENTS.search(clause)
            ):
                return True
    return False


def priority_reasons(history: PatientHistory | None) -> list[str]:
    """Every doctor-queue priority reason that applies, in a fixed order. Read only
    from the patient's own complaint and reported symptoms (never denied symptoms or
    medicines). Urgent always wins: the caller sets priority only without a full hit."""
    reasons = []
    headache = _headache_reason(history)
    if headache:
        reasons.append(headache)
    if history is not None and _breathless_on_exertion(
        [history.chief_complaint or "", *(history.associated_symptoms or [])]
    ):
        reasons.append(BREATHLESS_ON_EXERTION)
    return reasons


def combine_reasons(old: str | None, new: list[str]) -> str | None:
    """Old reasons (kept: priority is sticky) plus any new ones, joined for display."""
    out = [r for r in (old or "").split(REASON_SEPARATOR) if r]
    out += [r for r in new if r not in out]
    return REASON_SEPARATOR.join(out) or None


def priority_reason(history: PatientHistory | None) -> str | None:
    """All reasons joined with "; " (for example "Headache with known BP problem;
    Breathlessness on exertion"), or None."""
    return combine_reasons(None, priority_reasons(history))


def _headache_reason(history: PatientHistory | None) -> str | None:
    """A reason when the history has a headache (chief complaint or other symptoms)
    AND a BP problem among the patient's own known conditions; else None.
    HEADACHE_HIGH_BP if the condition says high BP, HEADACHE_BP_PROBLEM if it says
    only "BP". Medicines are never read."""
    if history is None:
        return None
    symptoms = [history.chief_complaint or "", *(history.associated_symptoms or [])]
    if not _has(symptoms, _HEADACHE):
        return None
    conditions = history.conditions or []
    if _has(conditions, _HIGH_BP):
        return HEADACHE_HIGH_BP
    if _has(conditions, _PLAIN_BP, _NOT_A_BP_PROBLEM):
        return HEADACHE_BP_PROBLEM
    return None
