from __future__ import annotations

from enterprise_hybrid_rag.common.schemas import Chunk, Citation, RetrievalHit
from enterprise_hybrid_rag.common.text import split_sentences, tokenize
from enterprise_hybrid_rag.guardrails.pii_prompt import has_prompt_injection, redact_pii


class EvidenceAnswerer:
    def answer(
        self,
        query: str,
        hits: list[RetrievalHit],
        chunks_by_id: dict[str, Chunk],
        *,
        inaccessible_candidate_count: int = 0,
    ) -> tuple[str, list[Citation], str, bool]:
        if not hits:
            if inaccessible_candidate_count:
                return (
                    (
                        "I cannot answer from your authorized knowledge base. "
                        "Relevant material may exist, but it is outside your current access scope."
                    ),
                    [],
                    "low",
                    True,
                )
            return (
                "I do not have enough authorized evidence to answer this question.",
                [],
                "low",
                True,
            )

        query_terms = set(tokenize(query))
        evidence_sentences: list[tuple[str, Chunk]] = []
        for hit in hits:
            chunk = chunks_by_id[hit.chunk_id]
            if has_prompt_injection(chunk.content):
                continue
            for sentence in split_sentences(chunk.content):
                sentence_terms = set(tokenize(sentence))
                if query_terms.intersection(sentence_terms):
                    evidence_sentences.append((sentence, chunk))
                    break
            if len(evidence_sentences) >= 3:
                break

        if not evidence_sentences:
            return (
                (
                    "I do not have enough grounded evidence in the retrieved sources "
                    "to answer confidently."
                ),
                [],
                "low",
                True,
            )

        citations: list[Citation] = []
        citation_ids: dict[str, str] = {}
        answer_parts: list[str] = []
        for index, (sentence, chunk) in enumerate(evidence_sentences, start=1):
            source_id = citation_ids.setdefault(chunk.document_id, f"S{len(citation_ids) + 1}")
            if not any(citation.document_id == chunk.document_id for citation in citations):
                citations.append(
                    Citation(
                        source_id=source_id,
                        document_id=chunk.document_id,
                        title=chunk.title,
                        page_number=chunk.page_number,
                        version=chunk.document_version,
                        source_uri=chunk.source_uri,
                    )
                )
            prefix = "" if index == 1 else " "
            answer_parts.append(f"{prefix}{sentence} [{source_id}]")

        confidence = "high" if len(evidence_sentences) >= 2 else "medium"
        return redact_pii("".join(answer_parts)), citations, confidence, False
