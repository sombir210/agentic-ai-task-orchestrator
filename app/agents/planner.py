"""Planner Agent — breaks a user request into a small list of subtasks."""
import json
import re
from typing import List
from app.agents.types import Subtask
from app.core.config import MAX_SUBTASKS
from app.core.logging_config import get_logger
from app.core.retry import with_retries
from app.services import gemini_client

logger = get_logger(__name__)

_PROMPT = """You are a Planner Agent in a multi-agent system.
Break the user's request into AT MOST {max_subtasks} concrete research subtasks.
Each subtask should be a short, self-contained question that can be answered
with a web search.

Return ONLY a JSON array of strings, no commentary. Example:
["What are the strengths of Python for backend?", "What are the strengths of Java for backend?"]

User request:
{user_request}
"""


def _parse_subtasks(text: str) -> List[str]:
    # Try direct JSON first, then fall back to extracting the first [...] block.
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return [str(x) for x in data if str(x).strip()]
    except Exception:  # noqa: BLE001
        pass
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            if isinstance(data, list):
                return [str(x) for x in data if str(x).strip()]
        except Exception:  # noqa: BLE001
            pass
    # Last resort: split lines
    return [ln.strip("-• ").strip() for ln in text.splitlines() if ln.strip()][:MAX_SUBTASKS]


async def plan(user_request: str) -> List[Subtask]:
    prompt = _PROMPT.format(max_subtasks=MAX_SUBTASKS, user_request=user_request)

    async def _call() -> str:
        return await gemini_client.generate(prompt, temperature=0.3)

    text = await with_retries(_call, label="planner")
    raw_subtasks = _parse_subtasks(text)[:MAX_SUBTASKS]
    subtasks = [Subtask(id=i + 1, description=desc) for i, desc in enumerate(raw_subtasks)]
    logger.info("Planner produced %d subtasks", len(subtasks))
    return subtasks
