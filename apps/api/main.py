from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from enterprise_hybrid_rag.auth.users import get_user
from enterprise_hybrid_rag.common.schemas import QueryRequest, QueryResponse
from enterprise_hybrid_rag.pipeline import RAGPipeline

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

app = FastAPI(
    title="Enterprise Hybrid RAG Platform",
    version="0.1.0",
    description=(
        "Secure enterprise RAG demo with hybrid retrieval, ACL filtering, "
        "reranking, citations, and evaluation."
    ),
)
pipeline = RAGPipeline()

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/users")
def users() -> list[dict]:
    return [user.model_dump() for user in pipeline.users()]


@app.get("/api/v1/security/access/{user_id}")
def accessible_documents(user_id: str) -> dict:
    try:
        user = get_user(user_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"user": user.model_dump(), "documents": pipeline.accessible_documents(user)}


@app.post("/api/v1/query", response_model=QueryResponse)
def query(
    request: QueryRequest,
    x_user_id: str | None = Header(default="eng-employee"),
) -> QueryResponse:
    try:
        user = get_user(x_user_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return pipeline.query(request.query, user, request.filters)


@app.get("/api/v1/traces")
def traces() -> list[dict]:
    return [trace.model_dump(mode="json") for trace in pipeline.trace_store.list_recent()]


@app.get("/api/v1/traces/{request_id}")
def trace(request_id: str) -> dict:
    stored = pipeline.trace_store.get(request_id)
    if not stored:
        raise HTTPException(status_code=404, detail="Trace not found")
    return stored.model_dump(mode="json")


@app.post("/api/v1/evaluations")
def run_evaluation() -> dict:
    from enterprise_hybrid_rag.evaluation.runner import run_golden_evaluation

    return run_golden_evaluation(pipeline).model_dump(mode="json")
