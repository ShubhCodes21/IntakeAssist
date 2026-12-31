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

_HEADACHE = re.compile(
    r"head\s?ache|head pain|pain in (?:my |his |her |the )?head"
    r"|\b(?:sir|sar)\s?(?:me\s|ke\s)?dard|सिर\s?(?:में\s)?दर्द|सर\s?(?:में\s)?दर्द|सिरदर्द"
)
_HIGH_BP = re.compile(
    r"high\s(?:bp|blood pressure)|\bbp\s(?:is\s)?high|hypertension|hypertensive"
    r"|raised\s(?:bp|blood pressure)|elevated\s(?:bp|blood pressure)"
    r"|\bbp\s(?:badha|zyada|jyada)|हाई\s?(?:बीपी|ब्लड प्रेशर)|बीपी\sहाई|उच्च\sरक्तचाप"
)
# An item that denies the sign, is about low / normal BP, or about someone else.
_NOT_THE_PATIENTS = re.compile(
    r"\b(?:no|not|never|without|denies|nahi|nahin)\b|नहीं|\blow\b|\bnormal\b|लो\s?बीपी"
    r"|\b(?:father|mother|brother|sister|family|dad|mom|papa|mummy|maa|bhai|behen|wife"
    r"|husband|son|daughter)\b|पिता|माँ|मां|भाई|बहन"
)


def _has(items: list[str], sign: re.Pattern[str]) -> bool:
    for item in items:
        text = normalize(item)
        if sign.search(text) and not _NOT_THE_PATIENTS.search(text):
            return True
    return False


def priority_reason(history: PatientHistory | None) -> str | None:
    """HEADACHE_HIGH_BP when the history has a headache (chief complaint or other
    symptoms) AND high BP among the patient's own known conditions; else None."""
    if history is None:
        return None
    symptoms = [history.chief_complaint or "", *(history.associated_symptoms or [])]
    if _has(symptoms, _HEADACHE) and _has(history.conditions or [], _HIGH_BP):
        return HEADACHE_HIGH_BP
    return None
