from __future__ import annotations

from enterprise_hybrid_rag.common.schemas import RetrievalHit


def reciprocal_rank_fusion(
    ranked_lists: list[list[RetrievalHit]], *, rrf_constant: int = 60, top_k: int = 20
) -> list[RetrievalHit]:
    scores: dict[str, float] = {}
    best_hit: dict[str, RetrievalHit] = {}
    sources: dict[str, set[str]] = {}
    for ranked_list in ranked_lists:
        for rank, hit in enumerate(ranked_list, start=1):
            scores[hit.chunk_id] = scores.get(hit.chunk_id, 0.0) + 1.0 / (rrf_constant + rank)
            best_hit.setdefault(hit.chunk_id, hit)
            sources.setdefault(hit.chunk_id, set()).add(hit.source)
    fused: list[RetrievalHit] = []
    for chunk_id, score in scores.items():
        hit = best_hit[chunk_id].model_copy()
        hit.score = score
        hit.source = "+".join(sorted(sources[chunk_id]))
        fused.append(hit)
    fused.sort(key=lambda item: item.score, reverse=True)
    return fused[:top_k]
