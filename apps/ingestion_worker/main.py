from __future__ import annotations

from collections import Counter

from enterprise_hybrid_rag.ingestion.corpus import load_chunks, load_documents


def main() -> None:
    documents = load_documents()
    chunks = load_chunks()
    by_department = Counter(chunk.department for chunk in chunks)
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    for department, count in sorted(by_department.items()):
        print(f"{department}: {count} chunks")


if __name__ == "__main__":
    main()
