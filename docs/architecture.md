# Architecture

The platform is structured as a production-style RAG service with local deterministic components for portfolio review.

## Request flow

1. The API receives a query and a demo identity from `X-User-Id`.
2. Query understanding rewrites simple follow-ups, detects exact identifiers, and flags unsafe intent.
3. BM25 and vector-style retrievers run over the same chunk corpus.
4. Reciprocal Rank Fusion merges rankings.
5. The authorization policy filters chunks before reranking.
6. The reranker reorders only authorized candidates.
7. Context building deduplicates parent sections.
8. The answer generator produces grounded answers with citations or refuses.
9. Trace events record timings and security audit notes.

## Production replacement map

| Local component | Production option |
| --- | --- |
| JSON sample corpus | S3, SharePoint, Google Drive, Confluence |
| Pure Python BM25 | OpenSearch or Elasticsearch |
| TF-IDF vector-style search | OpenSearch k-NN, pgvector, Qdrant, Weaviate |
| Deterministic reranker | BGE, Cohere Rerank, Jina, custom cross-encoder |
| Evidence answerer | LLM gateway with model routing |
| In-memory traces | OpenTelemetry, Prometheus, Langfuse, Phoenix |

## Data model

Every chunk carries document metadata: department, classification, allowed roles, allowed groups, region, version, effective date, source URI, and activity status. This metadata powers filtering, citations, version control, and audit records.
