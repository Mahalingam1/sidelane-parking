"""Lightweight language detection for English, Hindi, and Marathi."""

from __future__ import annotations

import re

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

# Keywords/fragments strongly indicative of Marathi vs Hindi.
# Avoid shared Nagpur place names (सीताबर्डी, धरमपेठ, सदर).
_MARATHI_HINTS = (
    "आहे",
    "आहेत",
    "पाहिजे",
    "कुठे",
    "जवळ",
    "माझी",
    "माझ्या",
    "माझा",
    "गाडी",
    "ठेवायची",
    "लावायची",
    "लावा",
    "मिळेल",
    "येथे",
    "इथे",
    "मदत",
    "भरले",
    "भरली",
    "झाले",
    "झाली",
    "पार्किंग कुठे",
    "सांगा",
    "दाखवा",
    "किंवा",
    "मध्ये",
    "चौकात",
    "रोडवर",
    "जागा",
)

_HINDI_HINTS = (
    "है",
    "हैं",
    "चाहिए",
    "चाहिये",
    "कहाँ",
    "कहां",
    "कहा",
    "पास",
    "मेरी",
    "मेरे",
    "मेरा",
    "गाड़ी",
    "खड़ी",
    "लगानी",
    "लगाना",
    "मिलेगी",
    "मिलेगा",
    "यहाँ",
    "यहां",
    "मदद",
    "भरा",
    "भरी",
    "फुल",
    "गया",
    "गई",
    "बताओ",
    "बताइए",
    "दिखाओ",
    "में",
    "के पास",
    "जगह",
)


def detect_language(text: str | None) -> str:
    """Detect language code ('mr', 'hi', or 'en') from user text."""
    if not text or not _DEVANAGARI_RE.search(text):
        return "en"

    normalized = text.strip()
    mr_score = 0
    hi_score = 0

    for hint in _MARATHI_HINTS:
        if hint in normalized:
            mr_score += 2 if " " in hint else 1
    for hint in _HINDI_HINTS:
        if hint in normalized:
            hi_score += 2 if " " in hint else 1

    # Retroflex 'ळ' is heavily characteristic of Marathi and rare in standard Hindi.
    if "ळ" in normalized:
        mr_score += 2

    if mr_score > hi_score:
        return "mr"
    return "hi"
