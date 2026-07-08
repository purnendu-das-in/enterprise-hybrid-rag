from __future__ import annotations

from enterprise_hybrid_rag.common.schemas import Chunk, RetrievalHit
from enterprise_hybrid_rag.common.text import tokenize


class DeterministicReranker:
    def rerank(
        self,
        query: str,
        hits: list[RetrievalHit],
        chunks_by_id: dict[str, Chunk],
        *,
        top_k: int = 8,
    ) -> list[RetrievalHit]:
        query_terms = set(tokenize(query))
        reranked: list[RetrievalHit] = []
        for hit in hits:
            chunk = chunks_by_id[hit.chunk_id]
            text = f"{chunk.title} {chunk.heading} {chunk.content}".lower()
            chunk_terms = set(tokenize(text))
            overlap = len(query_terms.intersection(chunk_terms))
            phrase_bonus = 0.15 if query.lower() in text else 0.0
            identifier_bonus = (
                0.25
                if any(term.isupper() and term in text.upper() for term in query.split())
                else 0.0
            )
            heading_bonus = 0.08 if query_terms.intersection(tokenize(chunk.heading)) else 0.0
            score = hit.score + overlap * 0.07 + phrase_bonus + identifier_bonus + heading_bonus
            reranked.append(
                hit.model_copy(update={"score": score, "source": f"{hit.source}+rerank"})
            )
        reranked.sort(key=lambda item: item.score, reverse=True)
        return reranked[:top_k]
