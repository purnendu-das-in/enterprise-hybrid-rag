from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from enterprise_hybrid_rag.chunking.parent_child import chunk_document
from enterprise_hybrid_rag.common.schemas import Chunk, Document

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CORPUS_PATH = ROOT / "data" / "sample_documents.json"


@lru_cache(maxsize=1)
def load_documents(path: str | Path = DEFAULT_CORPUS_PATH) -> list[Document]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Document.model_validate(item) for item in raw]


@lru_cache(maxsize=1)
def load_chunks(path: str | Path = DEFAULT_CORPUS_PATH) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in load_documents(path):
        chunks.extend(chunk_document(document))
    return chunks
