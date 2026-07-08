from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable

TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "which",
    "who",
    "with",
}

SYNONYMS = {
    "claim": ["reimburse", "reimbursement", "expense", "expenses"],
    "money": ["reimburse", "reimbursement", "expense"],
    "travel": ["business", "trip", "hotel"],
    "major": ["severity-one", "sev1", "critical"],
    "breach": ["incident", "security", "compromise"],
    "respond": ["response", "acknowledge", "containment"],
    "password": ["credential", "credentials", "mfa"],
    "vacation": ["leave", "pto", "annual"],
    "production": ["prod", "logs", "service"],
    "contractor": ["vendor", "third-party"],
}


def tokenize(text: str, *, keep_stopwords: bool = False) -> list[str]:
    tokens = [match.group(0).lower() for match in TOKEN_RE.finditer(text)]
    if keep_stopwords:
        return tokens
    return [token for token in tokens if token not in STOPWORDS]


def expanded_tokens(text: str) -> list[str]:
    tokens = tokenize(text)
    expanded = list(tokens)
    for token in tokens:
        expanded.extend(SYNONYMS.get(token, []))
    return expanded


def term_frequency(tokens: Iterable[str]) -> Counter[str]:
    return Counter(tokens)


def cosine_similarity(left: dict[str, float], right: dict[str, float]) -> float:
    shared = set(left).intersection(right)
    numerator = sum(left[token] * right[token] for token in shared)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def split_sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_RE.split(text.replace("\n", " ")) if part.strip()]
