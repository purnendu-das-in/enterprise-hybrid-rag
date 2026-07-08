from __future__ import annotations

import math
from collections import defaultdict

from enterprise_hybrid_rag.common.schemas import Chunk, RetrievalHit
from enterprise_hybrid_rag.common.text import cosine_similarity, expanded_tokens, term_frequency


class VectorStyleRetriever:
    """A deterministic local stand-in for dense retrieval.

    It uses query expansion plus TF-IDF cosine similarity. In production, replace this
    class with an embedding provider and vector index while preserving the interface.
    """

    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.chunk_tokens = [expanded_tokens(_searchable_text(chunk)) for chunk in chunks]
        self.document_frequency: dict[str, int] = defaultdict(int)
        for tokens in self.chunk_tokens:
            for token in set(tokens):
                self.document_frequency[token] += 1
        self.vectors = [self._tfidf(tokens) for tokens in self.chunk_tokens]

    def search(self, query: str, *, top_k: int = 30) -> list[RetrievalHit]:
        query_vector = self._tfidf(expanded_tokens(query))
        scored: list[tuple[float, Chunk]] = []
        for chunk, vector in zip(self.chunks, self.vectors, strict=True):
            score = cosine_similarity(query_vector, vector)
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [_hit(chunk, score, "vector") for score, chunk in scored[:top_k]]

    def _tfidf(self, tokens: list[str]) -> dict[str, float]:
        total_documents = max(len(self.chunks), 1)
        frequencies = term_frequency(tokens)
        return {
            token: frequency * math.log(1 + total_documents / (1 + self.document_frequency[token]))
            for token, frequency in frequencies.items()
        }


def _searchable_text(chunk: Chunk) -> str:
    return f"{chunk.title} {chunk.heading} {chunk.content}"


def _hit(chunk: Chunk, score: float, source: str) -> RetrievalHit:
    return RetrievalHit(
        chunk_id=chunk.chunk_id,
        document_id=chunk.document_id,
        title=chunk.title,
        heading=chunk.heading,
        score=score,
        source=source,
        page_number=chunk.page_number,
        version=chunk.document_version,
        classification=chunk.classification,
        content_preview=chunk.content[:280],
    )
