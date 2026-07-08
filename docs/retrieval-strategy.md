# Retrieval Strategy

The retriever is deliberately explicit instead of hiding the core logic inside a framework.

## Sparse retrieval

`BM25Retriever` indexes title, heading, document ID, and chunk content. It works well for exact identifiers such as `POL-FIN-104`, `SEC-IR-204`, `customer_classification_state`, `SOC 2`, and policy names.

## Vector-style retrieval

`VectorStyleRetriever` is a deterministic local substitute for dense embeddings. It applies query expansion and TF-IDF cosine similarity. The class has the same shape a real embedding retriever would need: initialize with chunks and return ranked `RetrievalHit` objects.

## Fusion

`reciprocal_rank_fusion` combines BM25 and vector-style rankings using:

```text
score = sum(1 / (rrf_constant + rank))
```

This avoids comparing incompatible raw BM25 and vector scores.

## Reranking

`DeterministicReranker` scores query and candidate together using overlap, phrase, identifier, and heading signals. In production this layer should be replaced by a cross-encoder reranker.

## Parent-child retrieval

The chunker splits documents by headings and emits child chunks with parent IDs. Retrieval uses the child chunk, while context building deduplicates parent sections so the final context has coverage without repeated fragments.
