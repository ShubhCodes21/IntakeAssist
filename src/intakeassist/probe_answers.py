"""Classify a patient's reply to a fixed probe question as yes / no / unclear.

No LLM. Used by red_flag_check: after a probe question, "yes" and "unclear" escalate
to a full red-flag hit (safe default), "no" continues the intake.

Rules, in order:
1. A "don't know" phrase ("pata nahi", "not sure", "पता नहीं") -> unclear.
2. A negated yes-phrase ("nahi ho raha", "नहीं आ रहा") and a polite no ("nahi ji",
   "ji nahi", "जी नहीं") count as a no word, not as yes + no.
3. Both yes and no words -> unclear; only yes -> yes; only no -> no; neither -> unclear.

All three languages' word lists are checked whatever the detected language, because
patients mix ("haan, sweating ho raha hai"). Words are matched whole, after
lowercasing, NFC and splitting on punctuation (incl. the danda).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Literal

Reply = Literal["yes", "no", "unclear"]

YES: dict[str, tuple[str, ...]] = {
    "en": ("yes", "yeah", "yep", "yup"),
    "hinglish": ("haan", "haa", "ha", "han", "haanji", "hanji", "ji", "ji haan", "ji ha",
                 "ho raha", "ho rahi", "ho rahe", "aa raha", "aa rahi", "aa rahe",
                 "ja raha", "ja rahi"),
    "hi": ("हाँ", "हां", "हा", "जी", "जी हाँ", "जी हां", "हाँजी", "हांजी",
           "हो रहा", "हो रही", "आ रहा", "आ रही", "जा रहा", "जा रही"),
}  # fmt: skip

NO: dict[str, tuple[str, ...]] = {
    "en": (
        "no",
        "nope",
        "not",
        "never",
        "nothing",
        "none",
        "nah",
        "nobody",
        "haven't",
        "hasn't",
        "didn't",
        "don't",
        "doesn't",
        "isn't",
        "aren't",
        "wasn't",
        "havent",
        "hasnt",
        "didnt",
        "dont",
        "doesnt",
        "isnt",
    ),
    "hinglish": ("nahi", "nahin", "nai", "nhi", "na", "naa"),
    "hi": ("नहीं", "नही", "ना", "न"),
}

DONT_KNOW: tuple[str, ...] = (
    "don't know", "dont know", "do not know", "not sure", "maybe", "can't say",
    "cannot say", "pata nahi", "pata nahin", "pta nahi", "maloom nahi", "malum nahi",
    "shayad", "पता नहीं", "मालूम नहीं", "शायद",
)  # fmt: skip

# yes-phrases that are negated by a preceding "no" word, e.g. "nahi ho raha"
_NEGATED = re.compile(
    r"\b(?:nahi|nahin|nai|nhi|not)\s+(?:ho|aa|ja)\s+rah[aie]\b"
    r"|(?:नहीं|नही)\s+(?:हो|आ|जा)\s+रह[ाीे]"
)
_POLITE_NO = re.compile(
    r"\bji\s+(?:nahi|nahin|nai|nhi|na)\b|\b(?:nahi|nahin|nai|nhi|na)\s+ji\b"
    r"|जी\s+(?:नहीं|नही|ना)|(?:नहीं|नही|ना)\s+जी"
)
# separators: anything that is not a letter/digit, a Devanagari character or an
# apostrophe; the danda and double danda are separators too
_SEPARATORS = re.compile(r"[^\w\u0900-\u0963\u0966-\u097f']+")


def _normalise(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold().replace("\u2019", "'")
    return " " + " ".join(_SEPARATORS.sub(" ", text).split()) + " "


def _has(text: str, phrases: tuple[str, ...]) -> bool:
    return any(f" {_normalise(p).strip()} " in text for p in phrases)


def classify_reply(text: str, language: str | None = None) -> Reply:
    """'yes' | 'no' | 'unclear' for a reply to a yes/no probe question.

    `language` is accepted for the caller's convenience; all word lists are used.
    """
    norm = _normalise(text)
    if _has(norm, DONT_KNOW):
        return "unclear"
    norm = _normalise(_POLITE_NO.sub(" nahi ", _NEGATED.sub(" nahi ", norm)))
    yes = any(_has(norm, words) for words in YES.values())
    no = any(_has(norm, words) for words in NO.values())
    if yes and no:
        return "unclear"
    if yes:
        return "yes"
    if no:
        return "no"
    return "unclear"
