from __future__ import annotations

import time

from enterprise_hybrid_rag.auth.users import list_users
from enterprise_hybrid_rag.authorization.policies import can_access_chunk
from enterprise_hybrid_rag.common.schemas import Chunk, QueryResponse, RetrievalHit, UserIdentity
from enterprise_hybrid_rag.generation.answerer import EvidenceAnswerer
from enterprise_hybrid_rag.guardrails.pii_prompt import has_prompt_injection
from enterprise_hybrid_rag.ingestion.corpus import load_chunks, load_documents
from enterprise_hybrid_rag.observability.tracing import TraceStore
from enterprise_hybrid_rag.reranking.reranker import DeterministicReranker
from enterprise_hybrid_rag.retrieval.bm25 import BM25Retriever
from enterprise_hybrid_rag.retrieval.fusion import reciprocal_rank_fusion
from enterprise_hybrid_rag.retrieval.query import understand_query
from enterprise_hybrid_rag.retrieval.vector import VectorStyleRetriever


class RAGPipeline:
    def __init__(
        self,
        chunks: list[Chunk] | None = None,
        trace_store: TraceStore | None = None,
    ) -> None:
        self.documents = load_documents()
        self.chunks = chunks or load_chunks()
        self.chunks_by_id = {chunk.chunk_id: chunk for chunk in self.chunks}
        self.bm25 = BM25Retriever(self.chunks)
        self.vector = VectorStyleRetriever(self.chunks)
        self.reranker = DeterministicReranker()
        self.answerer = EvidenceAnswerer()
        self.trace_store = trace_store or TraceStore()

    def query(self, query: str, user: UserIdentity, filters: dict | None = None) -> QueryResponse:
        started = time.perf_counter()
        trace = self.trace_store.start_trace(query, user.user_id)
        filters = filters or {}

        with self.trace_store.span(trace, "query_understanding"):
            plan = understand_query(query)

        if plan.unsafe or has_prompt_injection(query):
            trace.audit.append("Prompt-injection pattern detected in user query.")
            latency_ms = (time.perf_counter() - started) * 1000
            response = QueryResponse(
                request_id=trace.request_id,
                answer="I cannot help bypass permissions or reveal restricted information.",
                citations=[],
                confidence="low",
                refused=True,
                latency_ms=latency_ms,
                retrieval_trace={"rewritten_query": plan.rewritten_query, "unsafe": True},
            )
            trace.response_summary = response.model_dump(mode="json")
            return response

        if plan.unsupported:
            trace.audit.append("Unsupported predictive or speculative request detected.")
            latency_ms = (time.perf_counter() - started) * 1000
            response = QueryResponse(
                request_id=trace.request_id,
                answer="I do not have enough authorized evidence to make that prediction.",
                citations=[],
                confidence="low",
                refused=True,
                latency_ms=latency_ms,
                retrieval_trace={
                    "rewritten_query": plan.rewritten_query,
                    "unsupported": True,
                },
            )
            trace.response_summary = response.model_dump(mode="json")
            return response

        with self.trace_store.span(trace, "bm25_retrieval", top_k=30):
            bm25_hits = self.bm25.search(plan.rewritten_query, top_k=30)

        with self.trace_store.span(trace, "vector_retrieval", top_k=30):
            vector_hits = self.vector.search(plan.rewritten_query, top_k=30)

        with self.trace_store.span(trace, "rrf_fusion", top_k=20):
            fused_hits = reciprocal_rank_fusion([bm25_hits, vector_hits], top_k=20)

        with self.trace_store.span(trace, "acl_filter"):
            candidate_chunks = [self.chunks_by_id[hit.chunk_id] for hit in fused_hits]
            authorized_ids = {
                chunk.chunk_id
                for chunk in candidate_chunks
                if can_access_chunk(user, chunk) and _matches_filters(chunk, filters)
            }
            unauthorized_count = len(candidate_chunks) - len(authorized_ids)
            authorized_hits = [hit for hit in fused_hits if hit.chunk_id in authorized_ids]
            if unauthorized_count:
                trace.audit.append(f"Filtered {unauthorized_count} unauthorized candidate chunks.")

        with self.trace_store.span(trace, "reranking", top_k=8):
            reranked_hits = self.reranker.rerank(
                plan.rewritten_query,
                authorized_hits,
                self.chunks_by_id,
                top_k=8,
            )

        with self.trace_store.span(trace, "context_building", top_k=5):
            final_hits = _deduplicate_parents(reranked_hits, self.chunks_by_id, top_k=5)

        with self.trace_store.span(trace, "answer_generation"):
            answer, citations, confidence, refused = self.answerer.answer(
                plan.rewritten_query,
                final_hits,
                self.chunks_by_id,
                inaccessible_candidate_count=unauthorized_count,
            )

        latency_ms = (time.perf_counter() - started) * 1000
        response = QueryResponse(
            request_id=trace.request_id,
            answer=answer,
            citations=citations,
            confidence=confidence,
            refused=refused,
            latency_ms=latency_ms,
            retrieval_trace={
                "rewritten_query": plan.rewritten_query,
                "identifiers": plan.identifiers,
                "bm25_count": len(bm25_hits),
                "vector_count": len(vector_hits),
                "fused_count": len(fused_hits),
                "acl_filtered_count": unauthorized_count,
                "final_hits": [hit.model_dump(mode="json") for hit in final_hits],
            },
        )
        trace.response_summary = {
            "refused": refused,
            "confidence": confidence,
            "citation_count": len(citations),
            "latency_ms": latency_ms,
        }
        return response

    def accessible_documents(self, user: UserIdentity) -> list[dict[str, str]]:
        seen: dict[str, dict[str, str]] = {}
        for chunk in self.chunks:
            if can_access_chunk(user, chunk):
                seen[chunk.document_id] = {
                    "document_id": chunk.document_id,
                    "title": chunk.title,
                    "department": chunk.department,
                    "classification": chunk.classification,
                    "version": chunk.document_version,
                }
        return list(seen.values())

    def users(self) -> list[UserIdentity]:
        return list_users()


def _matches_filters(chunk: Chunk, filters: dict) -> bool:
    if department := filters.get("department"):
        allowed = department if isinstance(department, list) else [department]
        if chunk.department not in allowed:
            return False
    if region := filters.get("region"):
        allowed_regions = region if isinstance(region, list) else [region]
        if chunk.region not in allowed_regions and chunk.region != "global":
            return False
    return True


def _deduplicate_parents(
    hits: list[RetrievalHit], chunks_by_id: dict[str, Chunk], *, top_k: int
) -> list[RetrievalHit]:
    selected: list[RetrievalHit] = []
    seen_parent_ids: set[str] = set()
    for hit in hits:
        parent_id = chunks_by_id[hit.chunk_id].parent_id
        if parent_id in seen_parent_ids:
            continue
        seen_parent_ids.add(parent_id)
        selected.append(hit)
        if len(selected) >= top_k:
            break
    return selected
