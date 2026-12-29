"""Language detection for patient messages: en / hi / hinglish. No LLM.

1. Devanagari letters make up more than 30% of the letters -> hi.
2. At least 2 words from a romanised-Hindi word list -> hinglish.
3. Otherwise, a message too short to tell (fewer than 3 words, e.g. "ok", "50",
   "Dolo 650") keeps the previous language; a longer one is en.
"""

from __future__ import annotations

import re

from intakeassist.state import Language

DEVANAGARI_SHARE = 0.30
MIN_HINGLISH_HITS = 2
MIN_WORDS_TO_DECIDE = 3

# Common romanised-Hindi words in OPD chats. Words that are also everyday English
# ("me", "main", "to", "do", "hi", "the") are left out on purpose.
HINGLISH_WORDS = frozenset(
    """
    hai hain ho hoon hu tha thi nahi nahin nhi mat
    mujhe mujhko mera meri mere mein hum humko hamara aap aapko aapka tum
    ka ki ke ko se par aur bhi toh sirf kuch bahut zyada thoda kam
    kya kab kaise kitna kitne kitni kahan kyun
    raha rahi rahe gaya gayi gaye hua hui hota hoti lagta lagti lag kar karta karti
    din raat hafte mahine saal umar aaj kal abhi pehle baad
    dard bukhar bukhaar khansi zukam sardi sar sir pet seene chhati gala gale
    saans ulti chakkar kamzori khujli sujan jalan
    dawai dawa goli davai
    haan ji theek accha acha
    """.split()
)

_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_LATIN = re.compile(r"[A-Za-z]")
_WORD = re.compile(r"[a-z]+|[\u0900-\u097F]+|\d+")


def classify_language(text: str, previous: Language | None = None) -> Language:
    """Language of one patient message (see module docstring)."""
    dev = len(_DEVANAGARI.findall(text))
    latin = len(_LATIN.findall(text))
    if dev and dev / (dev + latin) > DEVANAGARI_SHARE:
        return Language.HI

    words = _WORD.findall(text.lower())
    hits = sum(w in HINGLISH_WORDS for w in words)
    if hits >= MIN_HINGLISH_HITS:
        return Language.HINGLISH

    if len(words) < MIN_WORDS_TO_DECIDE:
        return previous or Language.EN
    return Language.EN
