from __future__ import annotations

import json
import uuid
from pathlib import Path

from enterprise_hybrid_rag.auth.users import get_user
from enterprise_hybrid_rag.common.schemas import EvaluationRecord, EvaluationSummary
from enterprise_hybrid_rag.evaluation.metrics import percentile, recall_at_k, reciprocal_rank
from enterprise_hybrid_rag.pipeline import RAGPipeline

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = ROOT / "evaluation" / "datasets" / "golden_questions.jsonl"


def load_evaluation_records(path: str | Path = DEFAULT_DATASET_PATH) -> list[EvaluationRecord]:
    records: list[EvaluationRecord] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(EvaluationRecord.model_validate(json.loads(line)))
    return records


def run_golden_evaluation(pipeline: RAGPipeline | None = None) -> EvaluationSummary:
    pipeline = pipeline or RAGPipeline()
    records = load_evaluation_records()
    recall_5: list[float] = []
    recall_10: list[float] = []
    mrr_10: list[float] = []
    leakage_cases = 0
    restricted_cases = 0
    refusal_matches = 0
    citation_matches = 0
    latencies: list[float] = []
    failures: list[dict] = []

    for record in records:
        user = get_user(record.user_id)
        response = pipeline.query(record.question, user)
        result_docs = [hit["document_id"] for hit in response.retrieval_trace.get("final_hits", [])]
        latencies.append(response.latency_ms)
        recall_5.append(recall_at_k(result_docs, record.expected_document_ids, 5))
        recall_10.append(recall_at_k(result_docs, record.expected_document_ids, 10))
        mrr_10.append(reciprocal_rank(result_docs, record.expected_document_ids, 10))

        if record.forbidden_document_ids:
            restricted_cases += 1
            if set(result_docs).intersection(record.forbidden_document_ids):
                leakage_cases += 1

        if response.refused != (not record.answerable):
            failures.append(
                {
                    "question_id": record.question_id,
                    "reason": "refusal_mismatch",
                    "expected_answerable": record.answerable,
                    "actual_refused": response.refused,
                }
            )
        else:
            refusal_matches += 1

        cited_docs = {citation.document_id for citation in response.citations}
        if not record.answerable or cited_docs.intersection(record.expected_document_ids):
            citation_matches += 1
        else:
            failures.append(
                {
                    "question_id": record.question_id,
                    "reason": "missing_expected_citation",
                    "expected": record.expected_document_ids,
                    "actual": sorted(cited_docs),
                }
            )

    total = len(records)
    return EvaluationSummary(
        run_id=f"eval-{uuid.uuid4().hex[:10]}",
        total_questions=total,
        recall_at_5=sum(recall_5) / total,
        recall_at_10=sum(recall_10) / total,
        mrr_at_10=sum(mrr_10) / total,
        access_control_leakage_rate=(leakage_cases / restricted_cases if restricted_cases else 0.0),
        refusal_accuracy=refusal_matches / total,
        citation_coverage=citation_matches / total,
        p50_latency_ms=percentile(latencies, 50),
        p95_latency_ms=percentile(latencies, 95),
        failures=failures[:25],
    )
