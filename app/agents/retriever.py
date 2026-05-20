"""Retriever Agent — uses DuckDuckGo to fetch information for each subtask."""
from app.agents.types import Subtask, RetrievedInfo
from app.core.logging_config import get_logger
from app.core.retry import with_retries
from app.services import web_search

logger = get_logger(__name__)


async def retrieve(subtask: Subtask) -> RetrievedInfo:
    query = subtask.description

    async def _call() -> list:
        return await web_search.search(query)

    results = await with_retries(_call, label=f"retriever:{subtask.id}")
    logger.info("Retriever got %d results for subtask %d", len(results), subtask.id)
    return RetrievedInfo(subtask=subtask, query=query, results=results)
