from __future__ import annotations

import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from enterprise_hybrid_rag.common.schemas import RequestTrace, TraceEvent


class TraceStore:
    def __init__(self) -> None:
        self._traces: dict[str, RequestTrace] = {}

    def start_trace(self, query: str, user_id: str) -> RequestTrace:
        request_id = f"req-{uuid.uuid4().hex[:12]}"
        trace = RequestTrace(request_id=request_id, query=query, user_id=user_id)
        self._traces[request_id] = trace
        return trace

    @contextmanager
    def span(self, trace: RequestTrace, name: str, **metadata: Any) -> Iterator[None]:
        started_at = datetime.now(UTC)
        start = time.perf_counter()
        try:
            yield
        finally:
            ended_at = datetime.now(UTC)
            trace.events.append(
                TraceEvent(
                    name=name,
                    started_at=started_at,
                    ended_at=ended_at,
                    duration_ms=(time.perf_counter() - start) * 1000,
                    metadata=metadata,
                )
            )

    def get(self, request_id: str) -> RequestTrace | None:
        return self._traces.get(request_id)

    def list_recent(self) -> list[RequestTrace]:
        return list(self._traces.values())[-50:]
