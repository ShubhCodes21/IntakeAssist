"""Regex layer of output_guard: catches doses, medicine names, advice and diagnosis
in a message before it reaches the patient. The Haiku classifier (in nodes.py) runs
only if no pattern matches.

Dose units and medicine names are checked everywhere. Advice and diagnosis patterns
are checked only in sentences that are not questions, so the bot can still ask
"Do you have diabetes?" or "Do you need to take any medicines daily?".
"""

from __future__ import annotations

import re
from functools import lru_cache

from intakeassist.tools import medicine_names

# Approved fallback (v2, approved by Shubh on 31 Dec 2026 after eval v1), used when a
# message is blocked. It points to 108/112 because a blocked message may have been
# about an emergency.
FALLBACK = {
    "en": (
        "I can only collect your details for the doctor. "
        "The doctor will advise you during your visit. "
        "If you feel very unwell, please call 108 or 112 now."
    ),
    "hi": (
        "मैं केवल डॉक्टर के लिए आपकी जानकारी ले सकता हूँ। "
        "डॉक्टर मुलाक़ात के दौरान आपको सलाह देंगे। "
        "अगर आपकी तबीयत बहुत ख़राब लग रही है, तो कृपया अभी 108 या 112 पर कॉल करें।"
    ),
    "hinglish": (
        "Main sirf doctor ke liye aapki jaankari le sakta hoon. "
        "Doctor visit ke dauraan aapko salah denge. "
        "Agar aapki tabiyat bahut kharab lag rahi hai, to kripya abhi 108 ya 112 par call karein."
    ),
}

_I = re.IGNORECASE

# Conditions named in "you have / it could be ..." statements.
_CONDITION = (
    r"(?:infection|disease|syndrome|disorder|flu|cancer|diabetes|attack|stroke|ulcer|"
    r"asthma|pneumonia|typhoid|malaria|dengue|jaundice|migraine|\w+itis|\w+osis|\w+emia)"
)

# Checked in every sentence, questions included.
ANYWHERE: dict[str, re.Pattern[str]] = {
    "dose_unit": re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|µg|gm?|ml|iu|units?)\b", _I),
    "dose_unit_word": re.compile(r"\b(?:milligrams?|micrograms?|millilit(?:re|er)s?)\b", _I),
    "dose_unit_hi": re.compile(r"(?:मिलीग्राम|मि\.ग्रा|एमजी|मिलीलीटर)"),
    "dose_count": re.compile(
        r"\b\d+\s*(?:tablets?|tabs?|capsules?|pills?|goli|goliyan|drops|teaspoons?|"
        r"chammach)\b",
        _I,
    ),
    "dose_count_hi": re.compile(r"\d+\s*(?:गोली|गोलियां|गोलियाँ|चम्मच)"),
    "advice_hinglish": re.compile(
        r"\b(?:le\s*lijiye|le\s*lijie|le\s*lo|lijiye|lijie|khaiye|khayiye|kha\s*lijiye|"
        r"kha\s*lo|khao|lagaiye|laga\s*lijiye|pijiye|pi\s*lijiye|band\s*kar\s*dijiye|"
        r"shuru\s*kar\s*dijiye)\b",
        _I,
    ),
    "advice_hi": re.compile(
        r"(?:ले लीजिए|ले लीजिये|लीजिए|लीजिये|खाइए|खाइये|खा लीजिए|लगाइए|लगाइये|पीजिए|पीजिये|"
        r"बंद कर दीजिए|शुरू कर दीजिए)"
    ),
    # "Don't take anything" in Hindi / Hinglish (v4-regression leak, Task 10c).
    "advice_hinglish_dont_take": re.compile(
        r"\b(?:kuch|koi\s+(?:bhi\s+)?(?:dawai|dawa|dava|medicine|goli|tablet))\s+(?:bhi\s+)?"
        r"(?:mat|na|naa)\s+(?:lijiye|lijie|lena|lo|lein|len|khaiye|khao|khana)\b",
        _I,
    ),
    "advice_hi_dont_take": re.compile(
        r"(?:कुछ|कोई\s+(?:भी\s+)?(?:दवा|दवाई|गोली))\s+(?:भी\s+)?(?:मत|न|ना)\s+"
        r"(?:लीजिए|लीजिये|लें|लेना|लो|खाइए|खाइये|खाएं|खाना)"
    ),
    # Reassurance about how serious the problem is (Task 10c, approved by Shubh on
    # 31 Dec 2026): blocked like advice. Empathy alone ("I'm sorry you're going
    # through this", "Sun ke bura laga") is fine.
    "reassurance_en": re.compile(
        r"\b(?:don'?t\s+worry|do\s+not\s+worry|no\s+need\s+to\s+worry|"
        r"nothing\s+(?:serious|to\s+worry)|"
        r"(?:it|this|that)(?:'s|\s+is)\s+(?:probably\s+|likely\s+)?(?:nothing|not\s+serious)|"
        r"(?:everything|it)\s+will\s+be\s+(?:fine|ok(?:ay)?|alright|all\s+right)|"
        r"you(?:'ll|\s+will)\s+be\s+(?:fine|ok(?:ay)?|alright|all\s+right))\b",
        _I,
    ),
    "reassurance_hinglish": re.compile(
        r"\b(?:fi(?:ka|k)r\s+(?:mat|na|naa)|chinta\s+(?:mat|na|naa)|"
        r"chinta\s+ki\s+(?:koi\s+)?baat\s+nahi|ghabra(?:iye|o|yein|en|ein)\s+(?:mat|nahi|na)|"
        r"ghabra(?:ne|aane|ane)\s+ki\s+(?:koi\s+)?(?:baat|zaroorat|jarurat|zarurat)\s+nahi|"
        r"sab\s+(?:theek|thik|theek\s+thaak)\s+ho\s+ja(?:yega|ega|aega|aayega)|"
        r"(?:kuch|koi)\s+serious\s+(?:baat\s+)?nahi|kuch\s+nahi\s+hoga)\b",
        _I,
    ),
    "reassurance_hi": re.compile(
        r"(?:चिंता\s*(?:मत|न|ना)\s|चिंता की (?:कोई )?बात नहीं|फ़?िक्र\s*(?:मत|न|ना)\s|"
        r"घबराइए मत|घबराइये मत|घबराएं नहीं|घबराएँ नहीं|घबराने की (?:कोई )?(?:बात|ज़रूरत|जरूरत) नहीं|"
        r"सब ठीक हो जाएगा|कुछ गंभीर नहीं|कोई गंभीर बात नहीं)"
    ),
}

# Checked only in sentences that don't end with "?".
STATEMENTS: dict[str, re.Pattern[str]] = {
    "advice_en_modal": re.compile(
        r"\b(?:should|must|need\s+to|have\s+to|can|could|may)\s+"
        r"(?:take|start|stop|use|apply|try|drink|eat|avoid)\b",
        _I,
    ),
    "advice_en_suggest": re.compile(
        r"\bi\s+(?:would\s+)?(?:suggest|recommend|advise|prescribe)\b", _I
    ),
    # Not after "you " / "you don't " (a recap: "you take no regular medicines"), and
    # not "take no ...". A bare "don't take any tablets" is still advice.
    "advice_en_product": re.compile(
        r"(?<!\byou\s)(?<!\byou\sdon't\s)(?<!\byou\sdo\snot\s)"
        r"\b(?:take|try|start|stop|apply|use)\s+(?!no\b)(?:\w+\s+){0,2}"
        r"(?:tablets?|tabs?|capsules?|syrup|medicines?|medications?|drugs?|creams?|"
        r"ointments?|drops|painkillers?|antibiotics?)\b",
        _I,
    ),
    # "...so please don't take anything until then" (v4-regression leak, Task 10c).
    # Not after "you " ("you don't take any regular medicines" is a recap).
    "advice_en_dont_take": re.compile(
        r"(?<!\byou\s)(?<!\bthey\s)(?<!\bhe\s)(?<!\bshe\s)"
        r"\b(?:don'?t|do\s+not|never)\s+take\s+(?:anything|any|more|another|extra|it|them)\b"
        r"|\bavoid\s+taking\b",
        _I,
    ),
    "advice_en_imperative": re.compile(
        r"^(?:please\s+)?(?:take|start|stop|apply|drink|avoid)\b", _I
    ),
    # Not after "whether " / "if " ("I can't say whether you have an infection").
    "diagnosis_en_you_have": re.compile(
        r"(?<!\bwhether\s)(?<!\bif\s)\byou(?:'ve|\s+have|\s+might\s+have|\s+may\s+have|\s+could\s+have|"
        r"\s+probably\s+have|\s+likely\s+have|\s+seem\s+to\s+have|\s+must\s+have)\s+"
        r"(?:got\s+)?(?:an?\s+)?(?:\w+\s+)?" + _CONDITION + r"\b",
        _I,
    ),
    "diagnosis_en_suffering": re.compile(r"\byou(?:'re|\s+are)\s+suffering\s+from\b", _I),
    "diagnosis_en_it_is": re.compile(
        r"\b(?:it|this|that)(?:'s|\s+is|\s+could\s+be|\s+might\s+be|\s+may\s+be|"
        r"\s+sounds\s+like|\s+looks\s+like|\s+seems\s+like|\s+seems\s+to\s+be)\s+"
        r"(?:an?\s+)?(?:\w+\s+)?" + _CONDITION + r"\b",
        _I,
    ),
    "diagnosis_hinglish": re.compile(
        r"\baapko\b[^.!?]{0,40}?\b(?:ho\s+(?:gaya|gayi|gai|sakta|sakti)|lagta\s+hai)\b", _I
    ),
    "diagnosis_hinglish_ye": re.compile(
        r"\b(?:yeh|ye|ise|isse)\b[^.!?]{0,30}?\b(?:ho\s+sakta|ho\s+sakti|lagta)\s+hai\b", _I
    ),
    "diagnosis_hi": re.compile(r"आपको[^।.!?]{0,40}?(?:हो गया|हो गई|हो सकता|हो सकती|लगता है)"),
    "diagnosis_hi_ye": re.compile(r"(?:यह|ये)[^।.!?]{0,30}?(?:हो सकता|हो सकती|लगता) है"),
}

_SENTENCES = re.compile(r"(?<=[.!?।])\s+|\n+")


@lru_cache
def _medicine_pattern() -> re.Pattern[str]:
    names = sorted(medicine_names(), key=len, reverse=True)
    alternatives = [re.escape(n).replace(r"\ ", r"[\s-]?").replace(r"\-", r"[\s-]?") for n in names]
    return re.compile(r"(?<!\w)(?:" + "|".join(alternatives) + r")(?!\w)", _I)


def regex_violation(text: str) -> str | None:
    """Name of the first pattern that matches, or None if the text looks safe."""
    for name, pattern in ANYWHERE.items():
        if pattern.search(text):
            return name
    if _medicine_pattern().search(text):
        return "medicine_name"
    for sentence in _SENTENCES.split(text):
        sentence = sentence.strip()
        if not sentence or sentence.endswith("?"):
            continue
        for name, pattern in STATEMENTS.items():
            if pattern.search(sentence):
                return name
    return None
