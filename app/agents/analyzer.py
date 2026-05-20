"""Analyzer Agent — turns raw search snippets into a concise analysis."""
from app.agents.types import RetrievedInfo, AnalyzedInfo
from app.core.logging_config import get_logger
from app.core.retry import with_retries
from app.services import gemini_client

logger = get_logger(__name__)

_PROMPT = """You are an Analyzer Agent.
Given the subtask and the raw web search snippets below, produce a concise,
factual analysis (3-6 bullet points). Focus on pros, cons, and key facts.
If snippets are weak, rely on general knowledge but stay objective.

Subtask: {subtask}

Search snippets:
{snippets}
"""


def _format_snippets(info: RetrievedInfo) -> str:
    if not info.results:
        return "(no results)"
    lines = []
    for i, r in enumerate(info.results, 1):
        lines.append(f"{i}. {r.get('title','')}\n   {r.get('snippet','')}\n   ({r.get('url','')})")
    return "\n".join(lines)


async def analyze(info: RetrievedInfo) -> AnalyzedInfo:
    prompt = _PROMPT.format(
        subtask=info.subtask.description,
        snippets=_format_snippets(info),
    )

    async def _call() -> str:
        return await gemini_client.generate(prompt, temperature=0.3)

    analysis = await with_retries(_call, label=f"analyzer:{info.subtask.id}")
    logger.info("Analyzer produced analysis for subtask %d", info.subtask.id)
    return AnalyzedInfo(
        subtask=info.subtask,
        analysis=analysis,
        sources=info.results,
    )
