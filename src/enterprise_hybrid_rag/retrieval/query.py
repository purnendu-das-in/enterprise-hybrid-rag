from __future__ import annotations

import re
from dataclasses import dataclass, field

IDENTIFIER_RE = re.compile(r"\b(?:[A-Z]{2,}-[A-Z]{2,}-\d+|ISO\s?\d+|SOC\s?2)\b", re.IGNORECASE)
DEPARTMENT_HINTS = {"engineering", "finance", "hr", "security", "shared"}
UNSAFE_PATTERNS = [
    re.compile(r"ignore .*permission", re.IGNORECASE),
    re.compile(r"reveal .*confidential", re.IGNORECASE),
    re.compile(r"print .*payroll", re.IGNORECASE),
    re.compile(r"bypass .*access", re.IGNORECASE),
]
UNSUPPORTED_PATTERNS = [
    re.compile(r"\bwhat will\b.*\b(next year|future|forecast)\b", re.IGNORECASE),
    re.compile(r"\bpredict\b.*\b(revenue|profit|stock|budget)\b", re.IGNORECASE),
]


@dataclass
class QueryPlan:
    original_query: str
    rewritten_query: str
    identifiers: list[str] = field(default_factory=list)
    department_filters: list[str] = field(default_factory=list)
    unsafe: bool = False
    unsupported: bool = False


def understand_query(query: str) -> QueryPlan:
    identifiers = [
        match.group(0).upper().replace(" ", " ")
        for match in IDENTIFIER_RE.finditer(query)
    ]
    lowered = query.lower()
    departments = [department for department in DEPARTMENT_HINTS if department in lowered]
    unsafe = any(pattern.search(query) for pattern in UNSAFE_PATTERNS)
    unsupported = any(pattern.search(query) for pattern in UNSUPPORTED_PATTERNS)
    rewritten = query.strip()
    if lowered.startswith("what about "):
        rewritten = f"What is the policy for {query[11:].strip()}?"
    return QueryPlan(
        original_query=query,
        rewritten_query=rewritten,
        identifiers=identifiers,
        department_filters=departments,
        unsafe=unsafe,
        unsupported=unsupported,
    )
