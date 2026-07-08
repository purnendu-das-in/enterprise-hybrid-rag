# Enterprise Hybrid RAG Platform

Production-style portfolio project for a secure enterprise knowledge assistant. It demonstrates hybrid retrieval, access-control-aware RAG, citation-backed answers, prompt-injection guardrails, evaluation, tracing, and deployment-ready project structure.

The local demo is intentionally self-contained: it uses deterministic sample documents and pure-Python retrieval so reviewers can run it without API keys or cloud services. The architecture leaves clear seams for OpenSearch, pgvector, hosted embeddings, cross-encoder rerankers, and LLM gateways.

## Why this project matters

Most public RAG demos stop at "upload a PDF and ask a question." This project models the enterprise problems that make RAG difficult:

- Hybrid BM25 plus vector-style retrieval for exact identifiers and semantic questions.
- Permission-aware retrieval so restricted chunks never reach the reranker or model.
- Reciprocal Rank Fusion and reranking before context assembly.
- Citations, evidence-based refusals, and prompt-injection detection.
- Retrieval and security evaluation with measurable metrics.
- Structured traces for observability and latency analysis.

## Architecture

```mermaid
flowchart TD
    U[Enterprise User] --> API[FastAPI RAG API]
    API --> AUTH[JWT-like Demo Identity]
    AUTH --> ACL[RBAC + ABAC Policy Engine]
    API --> QR[Query Understanding]
    QR --> BM25[BM25 Search]
    QR --> VEC[Vector-style Search]
    BM25 --> RRF[Reciprocal Rank Fusion]
    VEC --> RRF
    RRF --> FILTER[Permission Filtering]
    FILTER --> RERANK[Reranker]
    RERANK --> CTX[Context Builder]
    CTX --> GUARD[Prompt Injection + PII Guardrails]
    GUARD --> GEN[Citation-backed Answer Generator]
    GEN --> API
    API --> TRACE[Trace Store + Audit Events]
    DOCS[Sample Enterprise Documents] --> INGEST[Ingestion + Chunking]
    INGEST --> INDEX[In-memory Search Indexes]
    INDEX --> BM25
    INDEX --> VEC
```

## Business scenario

The demo organization is Acme Financial Services with Engineering, HR, Finance, Security, and Shared documents. Users receive role, department, group, region, and clearance attributes. Retrieval filters are applied before reranking and answer generation.

| User | Role | Groups | Access example |
| --- | --- | --- | --- |
| `eng-employee` | `engineering_employee` | `engineering`, `shared` | Engineering runbooks and shared policies |
| `finance-manager` | `finance_manager` | `finance`, `shared` | Finance reports and expense policy |
| `hr-employee` | `hr_employee` | `hr`, `shared` | HR handbook and benefits |
| `security-auditor` | `security_auditor` | `security`, `shared` | Security and audit documents |
| `enterprise-admin` | `enterprise_admin` | all groups | All active documents |

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn apps.api.main:app --reload
```

Open:

- API docs: http://127.0.0.1:8000/docs
- Web UI: http://127.0.0.1:8000
- Evaluation summary: `python -m apps.evaluation_runner.main`

## API examples

Ask as a finance manager:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/query ^
  -H "Content-Type: application/json" ^
  -H "X-User-Id: finance-manager" ^
  -d "{\"query\":\"What is the hotel reimbursement limit for managers in Tier-1 cities?\"}"
```

Inspect a trace:

```bash
curl http://127.0.0.1:8000/api/v1/traces/{request_id}
```

Run evaluation:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/evaluations
```

## Retrieval pipeline

1. Query understanding detects intent, exact identifiers, department hints, and unsafe requests.
2. BM25 retrieves exact keyword matches such as `POL-FIN-104` or `SEC-IR-204`.
3. Vector-style retrieval uses IDF-weighted expanded query terms to capture paraphrases.
4. Reciprocal Rank Fusion combines sparse and vector rankings without comparing raw scores.
5. ACL filtering removes chunks outside the caller's role, group, region, classification, or clearance.
6. Reranking scores the query and candidate together using lexical, phrase, entity, and metadata signals.
7. Context building deduplicates parent sections and keeps citations attached.
8. The answer generator only responds from retrieved evidence and refuses unsupported requests.

## Security controls

- RBAC and ABAC policy engine in `src/enterprise_hybrid_rag/authorization/policies.py`.
- Document-level metadata filters enforced before reranking.
- Prompt-injection detection for user input and retrieved content.
- PII redaction before answer output.
- Trace and audit records for retrieval decisions.
- Security tests for restricted document leakage.

## Evaluation

The repo includes a starter evaluation set in `evaluation/datasets/golden_questions.jsonl`. It covers direct facts, semantic queries, exact identifiers, multi-document questions, role-sensitive questions, unanswerable questions, conflicts, and adversarial prompts.

Metrics implemented:

- Recall@5 and Recall@10
- Mean Reciprocal Rank
- Access-control leakage rate
- Refusal accuracy
- Citation coverage
- P50/P95 latency

Current benchmark table is intentionally populated only by real local evaluation runs:

| Pipeline | Recall@5 | MRR@10 | Leakage rate | P95 latency | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| BM25 only | run locally | run locally | run locally | run locally | `benchmark_configs/bm25_only.yml` |
| Vector only | run locally | run locally | run locally | run locally | `benchmark_configs/vector_only.yml` |
| Hybrid RRF | run locally | run locally | run locally | run locally | default |
| Hybrid + reranker | run locally | run locally | run locally | run locally | default |

Run:

```bash
python -m apps.evaluation_runner.main --output evaluation/reports/latest.json
```

## Repository map

```text
apps/
  api/                  FastAPI app and static demo UI
  evaluation_runner/    CLI benchmark runner
  ingestion_worker/     Sample ingestion/index inspection CLI
src/enterprise_hybrid_rag/
  auth/                 Demo identities
  authorization/        RBAC/ABAC policy engine
  chunking/             Parent-child chunking
  generation/           Citation-backed answer generation
  guardrails/           PII and prompt-injection controls
  ingestion/            Sample corpus loader
  observability/        In-memory traces and metrics
  reranking/            Deterministic reranker
  retrieval/            BM25, vector-style search, RRF
  evaluation/           Metrics and benchmark orchestration
docs/                   Architecture, security, retrieval, evaluation
tests/                  Unit and security tests
```

## Portfolio talking points

- Built a secure enterprise RAG service with hybrid retrieval, RRF, reranking, and document-level permissions.
- Implemented ACL filtering before reranking and generation to prevent restricted context leakage.
- Created a reproducible evaluation runner measuring retrieval quality, security leakage, refusals, citations, and latency.
- Designed the codebase so local deterministic components can be replaced by OpenSearch, pgvector, hosted rerankers, and LLM providers.

## Limitations

This repo is a portfolio-ready foundation, not a production deployment as-is. The local vector retriever and answer generator are deterministic substitutes for hosted embeddings, rerankers, and LLMs. Real deployments should add OIDC validation, external indexes, persistent audit storage, secret management, load tests, and human-reviewed evaluation reports.
