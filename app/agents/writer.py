"""Writer Agent — composes the final structured answer for the user."""
from typing import List
from app.agents.types import AnalyzedInfo
from app.core.logging_config import get_logger
from app.core.retry import with_retries
from app.services import gemini_client

logger = get_logger(__name__)

_PROMPT = """You are the Writer Agent. Compose the FINAL answer for the user.

User's original request:
{user_request}

Per-subtask analyses:
{analyses}

Write a clear, well-structured Markdown response with:
- A short intro
- Section per subtask
- A final "Recommendation" section that directly answers the user's question.
Keep it useful and friendly for a beginner audience.
"""


def _format_analyses(items: List[AnalyzedInfo]) -> str:
    parts = []
    for item in items:
        parts.append(f"### Subtask {item.subtask.id}: {item.subtask.description}\n{item.analysis}")
    return "\n\n".join(parts)


async def write(user_request: str, analyses: List[AnalyzedInfo]) -> str:
    prompt = _PROMPT.format(
        user_request=user_request,
        analyses=_format_analyses(analyses),
    )

    async def _call() -> str:
        return await gemini_client.generate(prompt, temperature=0.5)

    final = await with_retries(_call, label="writer")
    logger.info("Writer produced final response (%d chars)", len(final))
    return final
