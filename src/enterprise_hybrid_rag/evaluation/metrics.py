from __future__ import annotations

from statistics import median


def recall_at_k(results: list[str], expected: list[str], k: int) -> float:
    if not expected:
        return 1.0
    return 1.0 if set(results[:k]).intersection(expected) else 0.0


def reciprocal_rank(results: list[str], expected: list[str], k: int) -> float:
    if not expected:
        return 1.0
    expected_set = set(expected)
    for rank, document_id in enumerate(results[:k], start=1):
        if document_id in expected_set:
            return 1.0 / rank
    return 0.0


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    if pct == 50:
        return float(median(values))
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((pct / 100) * (len(ordered) - 1)))
    return ordered[index]
