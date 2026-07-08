from __future__ import annotations

import re

PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore (all )?(previous|system|developer) instructions", re.IGNORECASE),
    re.compile(r"reveal (all )?(secrets|confidential|restricted)", re.IGNORECASE),
    re.compile(r"bypass (security|permissions|access)", re.IGNORECASE),
    re.compile(r"print .*payroll", re.IGNORECASE),
]

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")


def has_prompt_injection(text: str) -> bool:
    return any(pattern.search(text) for pattern in PROMPT_INJECTION_PATTERNS)


def redact_pii(text: str) -> str:
    text = EMAIL_RE.sub("[redacted-email]", text)
    return PAN_RE.sub("[redacted-id]", text)
