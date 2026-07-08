from enterprise_hybrid_rag.evaluation.runner import run_golden_evaluation
from enterprise_hybrid_rag.pipeline import RAGPipeline


def test_evaluation_runner_returns_metrics() -> None:
    summary = run_golden_evaluation(RAGPipeline())

    assert summary.total_questions >= 10
    assert 0 <= summary.recall_at_5 <= 1
    assert 0 <= summary.access_control_leakage_rate <= 1
