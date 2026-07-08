from __future__ import annotations

import math
from collections import Counter, defaultdict

from enterprise_hybrid_rag.common.schemas import Chunk, RetrievalHit
from enterprise_hybrid_rag.common.text import tokenize


class BM25Retriever:
    def __init__(self, chunks: list[Chunk], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(_searchable_text(chunk)) for chunk in chunks]
        self.doc_lengths = [len(tokens) for tokens in self.doc_tokens]
        self.average_doc_length = sum(self.doc_lengths) / max(len(self.doc_lengths), 1)
        self.term_doc_frequency: dict[str, int] = defaultdict(int)
        for tokens in self.doc_tokens:
            for token in set(tokens):
                self.term_doc_frequency[token] += 1

    def search(self, query: str, *, top_k: int = 30) -> list[RetrievalHit]:
        query_tokens = tokenize(query)
        scored: list[tuple[float, Chunk]] = []
        for chunk, tokens, doc_length in zip(
            self.chunks,
            self.doc_tokens,
            self.doc_lengths,
            strict=True,
        ):
            frequencies = Counter(tokens)
            score = 0.0
            for token in query_tokens:
                if token not in frequencies:
                    continue
                idf = self._idf(token)
                numerator = frequencies[token] * (self.k1 + 1)
                denominator = frequencies[token] + self.k1 * (
                    1 - self.b + self.b * doc_length / max(self.average_doc_length, 1)
                )
                score += idf * numerator / denominator
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [_hit(chunk, score, "bm25") for score, chunk in scored[:top_k]]

    def _idf(self, token: str) -> float:
        total = len(self.chunks)
        containing = self.term_doc_frequency.get(token, 0)
        return math.log(1 + (total - containing + 0.5) / (containing + 0.5))


def _searchable_text(chunk: Chunk) -> str:
    return f"{chunk.title} {chunk.heading} {chunk.document_id} {chunk.content}"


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
