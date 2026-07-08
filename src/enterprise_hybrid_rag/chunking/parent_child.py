from __future__ import annotations

import re

from enterprise_hybrid_rag.common.schemas import Chunk, Document
from enterprise_hybrid_rag.common.text import tokenize

HEADING_RE = re.compile(r"^##\s+(?P<heading>.+)$", re.MULTILINE)


def chunk_document(document: Document) -> list[Chunk]:
    sections = _split_markdown_sections(document.content)
    chunks: list[Chunk] = []
    for section_index, (heading, body) in enumerate(sections, start=1):
        tokens = tokenize(body, keep_stopwords=True)
        token_budget = 120
        windows = [
            tokens[i : i + token_budget]
            for i in range(0, len(tokens), token_budget)
        ] or [[]]
        if len(windows) == 1:
            child_bodies = [body.strip()]
        else:
            child_bodies = [" ".join(window) for window in windows]
        for child_index, child_body in enumerate(child_bodies, start=1):
            page_number = max(1, section_index)
            chunk_id = f"{document.document_id}-s{section_index:02d}-c{child_index:02d}"
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    parent_id=f"{document.document_id}-s{section_index:02d}",
                    document_id=document.document_id,
                    title=document.title,
                    heading=heading,
                    department=document.department,
                    classification=document.classification,
                    allowed_roles=document.allowed_roles,
                    allowed_groups=document.allowed_groups,
                    region=document.region,
                    document_version=document.document_version,
                    effective_date=document.effective_date,
                    source_uri=document.source_uri,
                    page_number=page_number,
                    is_active=document.is_active,
                    content=child_body,
                )
            )
    return chunks


def _split_markdown_sections(content: str) -> list[tuple[str, str]]:
    matches = list(HEADING_RE.finditer(content))
    if not matches:
        return [("Document", content)]
    sections: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        sections.append((match.group("heading").strip(), content[start:end].strip()))
    return sections
