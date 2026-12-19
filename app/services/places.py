"""Landmark & area fuzzy matching across English, Hindi, and Marathi aliases."""

from __future__ import annotations

import re

from rapidfuzz import fuzz
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Landmark

# Keep Devanagari characters (\u0900-\u097F) and word chars; strip punctuation.
_PUNCT_RE = re.compile(r"[^\w\s\u0900-\u097F]", flags=re.UNICODE)
_MULTI_SPACE_RE = re.compile(r"\s+")

_STOP_WORDS = {
    # English conversational fillers
    "parking",
    "park",
    "near",
    "in",
    "at",
    "by",
    "around",
    "close",
    "to",
    "me",
    "need",
    "want",
    "find",
    "where",
    "is",
    "for",
    "car",
    "spot",
    "slot",
    "lane",
    "area",
    "please",
    "nagpur",
    "the",
    "a",
    "an",
    # Hindi fillers
    "पार्किंग",
    "पार्क",
    "चाहिए",
    "चाहिये",
    "कहाँ",
    "कहां",
    "कहा",
    "है",
    "हैं",
    "में",
    "मे",
    "के",
    "की",
    "का",
    "पास",
    "नज़दीक",
    "नजदीक",
    "गाड़ी",
    "गाडी",
    "जगह",
    "बताओ",
    "बताइए",
    "नागपुर",
    # Marathi fillers
    "आहे",
    "आहेत",
    "पाहिजे",
    "कुठे",
    "जवळ",
    "मध्ये",
    "येथे",
    "इथे",
    "माझी",
    "गाडी",
    "ठेवायची",
    "लावायची",
    "जागा",
    "सांगा",
    "दाखवा",
    "नागपूर",
}


def normalize_place_query(text: str) -> str:
    """Normalize text for fuzzy landmark matching while preserving Devanagari."""
    cleaned = _PUNCT_RE.sub(" ", text.lower())
    cleaned = _MULTI_SPACE_RE.sub(" ", cleaned).strip()
    if not cleaned:
        return ""
    tokens = [tok for tok in cleaned.split(" ") if tok and tok not in _STOP_WORDS]
    # If every word was a stop word (unlikely for a place), keep cleaned string.
    return " ".join(tokens) if tokens else cleaned


def resolve_landmark(
    db: Session,
    query: str,
    threshold: float | None = None,
) -> tuple[Landmark | None, float]:
    """Fuzzy-match free text against landmark names and Hindi/Marathi aliases.

    Returns (best_landmark_or_none, score_0_to_100).
    """
    if threshold is None:
        threshold = settings.fuzzy_match_threshold

    norm_query = normalize_place_query(query)
    raw_query = _MULTI_SPACE_RE.sub(" ", _PUNCT_RE.sub(" ", query.lower())).strip()
    if not norm_query and not raw_query:
        return None, 0.0

    # Pure generic queries like "parking" or "need parking" shouldn't accidentally match.
    if norm_query in _STOP_WORDS:
        return None, 0.0

    landmarks = db.execute(select(Landmark)).scalars().all()
    if not landmarks:
        return None, 0.0

    best_landmark: Landmark | None = None
    best_score = 0.0

    for lm in landmarks:
        candidates = [lm.name, *(lm.aliases or [])]
        for cand in candidates:
            norm_cand = _MULTI_SPACE_RE.sub(" ", _PUNCT_RE.sub(" ", cand.lower())).strip()
            if not norm_cand:
                continue

            if norm_query == norm_cand or raw_query == norm_cand:
                return lm, 100.0

            # Combine token_sort_ratio / WRatio with substring guard for very short aliases.
            ratio = fuzz.ratio(norm_query, norm_cand)
            token_score = fuzz.token_set_ratio(norm_query, norm_cand)
            score = max(ratio, token_score * 0.96)

            # Exact word-contained alias inside a longer sentence (e.g. "सदर बाजार में पार्किंग")
            if len(norm_cand) >= 3 and f" {norm_cand} " in f" {norm_query} ":
                score = max(score, 95.0)

            if score > best_score:
                best_score = score
                best_landmark = lm

    if best_landmark is not None and best_score >= threshold:
        return best_landmark, round(best_score, 1)
    return None, round(best_score, 1)
