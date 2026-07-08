from enterprise_hybrid_rag.auth.users import get_user
from enterprise_hybrid_rag.pipeline import RAGPipeline
from enterprise_hybrid_rag.retrieval.fusion import reciprocal_rank_fusion


def test_rrf_combines_ranked_lists() -> None:
    pipeline = RAGPipeline()
    bm25 = pipeline.bm25.search("POL-FIN-104", top_k=5)
    vector = pipeline.vector.search("business travel reimbursement", top_k=5)

    fused = reciprocal_rank_fusion([bm25, vector], top_k=5)

    assert fused
    assert any(hit.document_id == "expense-policy-v3" for hit in fused)


def test_exact_identifier_retrieves_security_control_for_auditor() -> None:
    pipeline = RAGPipeline()
    response = pipeline.query("What does SEC-IR-204 require?", get_user("security-auditor"))

    assert not response.refused
    assert any(
        citation.document_id == "incident-response-sec-ir-204"
        for citation in response.citations
    )
    assert "15 minutes" in response.answer
