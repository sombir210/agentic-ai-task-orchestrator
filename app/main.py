"""FastAPI entrypoint."""
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field

from app.core.logging_config import setup_logging, get_logger
from app.orchestrator import run_stream

setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="Agentic AI Multi-Step Task Orchestrator",
    version="1.0.0",
    description="Planner → Retriever → Analyzer → Writer pipeline with streaming output.",
)


class TaskRequest(BaseModel):
    query: str = Field(..., min_length=3, description="The user's complex request.")


@app.get("/health")
async def health() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@app.post("/orchestrate")
async def orchestrate(req: TaskRequest) -> StreamingResponse:
    """Stream NDJSON events as the multi-agent pipeline runs."""
    logger.info("New orchestration request: %s", req.query)
    return StreamingResponse(
        run_stream(req.query),
        media_type="application/x-ndjson",
    )
