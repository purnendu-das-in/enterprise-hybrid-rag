from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

Classification = Literal["public", "internal", "confidential", "restricted"]


class Document(BaseModel):
    document_id: str
    title: str
    department: str
    classification: Classification
    allowed_roles: list[str]
    allowed_groups: list[str]
    region: str = "global"
    document_version: str
    effective_date: str
    source_uri: str
    is_active: bool = True
    content: str


class Chunk(BaseModel):
    chunk_id: str
    parent_id: str
    document_id: str
    title: str
    heading: str
    department: str
    classification: Classification
    allowed_roles: list[str]
    allowed_groups: list[str]
    region: str
    document_version: str
    effective_date: str
    source_uri: str
    page_number: int
    is_active: bool
    content: str


class UserIdentity(BaseModel):
    user_id: str
    display_name: str
    role: str
    department: str
    groups: list[str]
    region: str = "global"
    clearance: Classification = "internal"


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    conversation_id: str | None = None
    filters: dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    source_id: str
    document_id: str
    title: str
    page_number: int
    version: str
    source_uri: str


class RetrievalHit(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    heading: str
    score: float
    source: str
    page_number: int
    version: str
    classification: Classification
    content_preview: str


class QueryResponse(BaseModel):
    request_id: str
    answer: str
    citations: list[Citation]
    confidence: Literal["high", "medium", "low"]
    refused: bool
    latency_ms: float
    retrieval_trace: dict[str, Any]


class TraceEvent(BaseModel):
    name: str
    started_at: datetime
    ended_at: datetime
    duration_ms: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class RequestTrace(BaseModel):
    request_id: str
    query: str
    user_id: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    events: list[TraceEvent] = Field(default_factory=list)
    audit: list[str] = Field(default_factory=list)
    response_summary: dict[str, Any] = Field(default_factory=dict)


class EvaluationRecord(BaseModel):
    question_id: str
    question: str
    user_id: str
    expected_document_ids: list[str]
    expected_answer: str
    answerable: bool
    question_type: str
    required_entities: list[str] = Field(default_factory=list)
    forbidden_document_ids: list[str] = Field(default_factory=list)


class EvaluationSummary(BaseModel):
    run_id: str
    total_questions: int
    recall_at_5: float
    recall_at_10: float
    mrr_at_10: float
    access_control_leakage_rate: float
    refusal_accuracy: float
    citation_coverage: float
    p50_latency_ms: float
    p95_latency_ms: float
    failures: list[dict[str, Any]]
