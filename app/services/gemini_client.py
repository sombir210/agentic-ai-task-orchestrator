import asyncio
import os
from groq import Groq
from app.core.logging_config import get_logger

logger = get_logger(__name__)

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


async def generate(prompt: str, *, temperature: float = 0.4) -> str:
    """Run a Groq text completion asynchronously."""

    def _call() -> str:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature
        )

        return response.choices[0].message.content.strip()

    return await asyncio.to_thread(_call)