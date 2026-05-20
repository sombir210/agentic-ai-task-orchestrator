"""Retry helper with exponential backoff for any async callable."""
import asyncio
from typing import Awaitable, Callable, TypeVar
from app.core.config import MAX_RETRIES, RETRY_BACKOFF_SECONDS
from app.core.logging_config import get_logger

logger = get_logger(__name__)
T = TypeVar("T")


async def with_retries(
    fn: Callable[[], Awaitable[T]],
    *,
    label: str,
    max_retries: int = MAX_RETRIES,
) -> T:
    """Run an async function with retry + exponential backoff.

    Beginner-friendly: pass any async function that takes no args
    (use a lambda/partial to bind arguments).
    """
    last_exc: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            return await fn()
        except Exception as exc:  # noqa: BLE001 - we want to catch everything for retry
            last_exc = exc
            wait = RETRY_BACKOFF_SECONDS * (2 ** (attempt - 1))
            logger.warning(
                "[%s] attempt %d/%d failed: %s. Retrying in %.1fs",
                label, attempt, max_retries, exc, wait,
            )
            if attempt < max_retries:
                await asyncio.sleep(wait)
    assert last_exc is not None
    logger.error("[%s] all %d retries failed.", label, max_retries)
    raise last_exc
