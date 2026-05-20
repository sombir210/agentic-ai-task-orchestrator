"""Orchestrator — coordinates all agents using asyncio.Queue + manual batching.

Event flow (each step pushed onto an asyncio.Queue, consumed by the HTTP
StreamingResponse handler):

    user_request
        │
        ▼
   [Planner]  ──► subtasks
        │
        ▼
   asyncio.Queue (subtask queue)
        │
        ▼
   batches of N  ──► [Retriever] (parallel within batch)
                            │
                            ▼
                      [Analyzer] (parallel within batch)
        │
        ▼
   collected analyses
        │
        ▼
   [Writer] ──► final answer
"""
import asyncio
import json
from typing import AsyncIterator, List
from app.agents import planner, retriever, analyzer, writer
from app.agents.types import Subtask, AnalyzedInfo
from app.core.config import BATCH_SIZE
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Sentinel placed on the event queue to signal "stream is done".
_DONE = object()


def _event(event_type: str, **data) -> str:
    """Format an event as a single newline-delimited JSON line (NDJSON)."""
    payload = {"type": event_type, **data}
    return json.dumps(payload, ensure_ascii=False) + "\n"


async def _process_subtask(sub: Subtask, events: asyncio.Queue) -> AnalyzedInfo | None:
    try:
        await events.put(_event("status", message=f"Retrieving info for: {sub.description}"))
        retrieved = await retriever.retrieve(sub)

        await events.put(_event("status", message=f"Analyzing results for: {sub.description}"))
        analyzed = await analyzer.analyze(retrieved)

        await events.put(_event(
            "subtask_done",
            id=sub.id,
            description=sub.description,
            analysis=analyzed.analysis,
        ))
        return analyzed
    except Exception as exc:  # noqa: BLE001
        logger.exception("Subtask %d failed permanently", sub.id)
        await events.put(_event(
            "error",
            id=sub.id,
            message=f"Subtask failed: {exc}",
        ))
        return None


async def _drive(user_request: str, events: asyncio.Queue) -> None:
    """The actual orchestration logic. Pushes events onto the queue."""
    try:
        await events.put(_event("status", message="Planning task…"))
        subtasks: List[Subtask] = await planner.plan(user_request)
        await events.put(_event(
            "plan",
            subtasks=[{"id": s.id, "description": s.description} for s in subtasks],
        ))

        if not subtasks:
            await events.put(_event("error", message="Planner returned no subtasks."))
            return

        # Manual batching: chunk subtasks and process each chunk concurrently.
        analyses: List[AnalyzedInfo] = []
        for i in range(0, len(subtasks), BATCH_SIZE):
            batch = subtasks[i : i + BATCH_SIZE]
            await events.put(_event(
                "status",
                message=f"Processing batch {i // BATCH_SIZE + 1} "
                        f"({len(batch)} subtasks in parallel)…",
            ))
            results = await asyncio.gather(
                *[_process_subtask(s, events) for s in batch],
                return_exceptions=False,
            )
            analyses.extend([r for r in results if r is not None])

        if not analyses:
            await events.put(_event("error", message="All subtasks failed."))
            return

        await events.put(_event("status", message="Generating final response…"))
        final = await writer.write(user_request, analyses)
        await events.put(_event("final", answer=final))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Orchestrator crashed")
        await events.put(_event("error", message=f"Orchestrator failed: {exc}"))
    finally:
        await events.put(_DONE)


async def run_stream(user_request: str) -> AsyncIterator[str]:
    """Public entrypoint used by the FastAPI route.

    Yields NDJSON event lines as they become available.
    """
    events: asyncio.Queue = asyncio.Queue()
    task = asyncio.create_task(_drive(user_request, events))
    try:
        while True:
            item = await events.get()
            if item is _DONE:
                break
            yield item  # type: ignore[misc]
    finally:
        await task
