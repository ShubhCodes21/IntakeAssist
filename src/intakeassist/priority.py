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
# An item that denies the sign, or is about low / normal BP.
_DENIED = re.compile(
    r"\b(?:no|not|never|without|denies|nahi|nahin)\b|नहीं|\blow\b|\bnormal\b|लो\s?बीपी"
)

# Relatives, by relation (Shubh, 31 Dec 2026). When a family member types for the
# patient ("papa ki saans seedhi chadhne pe phoolti hai", "mummy ko sir dard hai, unhe
# BP hai"), that relative IS the patient. Only a relative who is NOT the patient is
# excluded ("mere bhai ko BP hai" when the patient types for themselves). Who the
# patient is comes from the chief complaint and the first patient message; when it is
# unclear, priority is set (it only changes the queue order).
_RELATIONS: dict[str, tuple[str, ...]] = {
    "father": ("father", "dad", "daddy", "papa", "pappa", "pitaji", "पिता", "पिताजी", "पापा"),
    "mother": ("mother", "mom", "mummy", "mumma", "maa", "mata", "mataji", "माँ", "मां",
               "मम्मी", "माता", "माताजी"),
    "brother": ("brother", "bhai", "bhaiya", "भाई", "भैया"),
    "sister": ("sister", "behen", "bahen", "behan", "didi", "बहन", "दीदी"),
    "wife": ("wife", "patni", "पत्नी"),
    "husband": ("husband", "pati", "पति"),
    "son": ("son", "beta", "बेटा"),
    "daughter": ("daughter", "beti", "बेटी"),
    "grandparent": ("grandfather", "grandmother", "grandpa", "grandma", "dada", "dadi",
                    "nana", "nani", "दादा", "दादी", "नाना", "नानी"),
    "family": ("family", "parivar", "परिवार"),
}  # fmt: skip


def _word(term: str) -> str:
    term = re.escape(normalize(term))
    if term[0].isascii():
        return rf"\b{term}\b"
    return rf"(?<![\u0900-\u097f]){term}(?![\u0900-\u097f])"  # whole Devanagari word


_RELATION_RE = {
    relation: re.compile("|".join(_word(t) for t in terms))
    for relation, terms in _RELATIONS.items()
}


def _relations(text: str) -> set[str]:
    text = normalize(text)
    return {relation for relation, pattern in _RELATION_RE.items() if pattern.search(text)}


def _someone_else(text: str, patient: set[str]) -> bool:
    """True if `text` names a relative who is not the patient."""
    return bool(_relations(text) - patient)


def _has(
    items: list[str],
    sign: re.Pattern[str],
    patient: set[str],
    also_not: re.Pattern[str] | None = None,
) -> bool:
    for item in items:
        text = normalize(item)
        if not sign.search(text) or _DENIED.search(text) or _someone_else(text, patient):
            continue
        if also_not is None or not also_not.search(text):
            return True
    return False


def _breathless_on_exertion(items: list[str], patient: set[str]) -> bool:
    """Breathlessness and stairs / climbing / fast walking in the same clause of one
    item, and that clause neither denies it nor is about someone else."""
    for item in items:
        for clause in _CLAUSE.split(normalize(item)):
            if (
                _BREATHLESS.search(clause)
                and _EXERTION.search(clause)
                and not _DENIED.search(clause)
                and not _someone_else(clause, patient)
            ):
                return True
    return False


def priority_reasons(history: PatientHistory | None, first_message: str = "") -> list[str]:
    """Every doctor-queue priority reason that applies, in a fixed order. Read only
    from the patient's own complaint and reported symptoms (never denied symptoms or
    medicines). Urgent always wins: the caller sets priority only without a full hit.
    `first_message`: the first patient message, which usually says whom the chat is
    about ("papa ko ...")."""
    if history is None:
        return []
    # The relatives named in the complaint or the opening message are the patient.
    patient = _relations(history.chief_complaint or "") | _relations(first_message)
    reasons = []
    headache = _headache_reason(history, patient)
    if headache:
        reasons.append(headache)
    if _breathless_on_exertion(
        [history.chief_complaint or "", *(history.associated_symptoms or [])], patient
    ):
        reasons.append(BREATHLESS_ON_EXERTION)
    return reasons


def combine_reasons(old: str | None, new: list[str]) -> str | None:
    """Old reasons (kept: priority is sticky) plus any new ones, joined for display."""
    out = [r for r in (old or "").split(REASON_SEPARATOR) if r]
    out += [r for r in new if r not in out]
    return REASON_SEPARATOR.join(out) or None


def priority_reason(history: PatientHistory | None, first_message: str = "") -> str | None:
    """All reasons joined with "; " (for example "Headache with known BP problem;
    Breathlessness on exertion"), or None."""
    return combine_reasons(None, priority_reasons(history, first_message))


def _headache_reason(history: PatientHistory, patient: set[str]) -> str | None:
    """A reason when the history has a headache (chief complaint or other symptoms)
    AND a BP problem among the patient's own known conditions; else None.
    HEADACHE_HIGH_BP if the condition says high BP, HEADACHE_BP_PROBLEM if it says
    only "BP". Medicines are never read."""
    symptoms = [history.chief_complaint or "", *(history.associated_symptoms or [])]
    if not _has(symptoms, _HEADACHE, patient):
        return None
    conditions = history.conditions or []
    if _has(conditions, _HIGH_BP, patient):
        return HEADACHE_HIGH_BP
    if _has(conditions, _PLAIN_BP, patient, _NOT_A_BP_PROBLEM):
        return HEADACHE_BP_PROBLEM
    return None
