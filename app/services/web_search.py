"""Async wrapper around the DuckDuckGo (ddgs) web search library."""
import asyncio
from typing import List, Dict
from ddgs import DDGS
from app.core.config import SEARCH_RESULTS_PER_QUERY
from app.core.logging_config import get_logger

logger = get_logger(__name__)


async def search(query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> List[Dict[str, str]]:
    """Run a DuckDuckGo search asynchronously and return simple dicts."""
    def _call() -> List[Dict[str, str]]:
        out: List[Dict[str, str]] = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                out.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                })
        return out

    try:
        return await asyncio.to_thread(_call)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Search failed for '%s': %s", query, exc)
        return []
