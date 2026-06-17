import os
from groq import AsyncGroq
from openai import AsyncOpenAI
from src.config.settings import get_settings

_client: AsyncGroq | None = None
_gemini_client: AsyncOpenAI | None = None


def get_llm_client() -> AsyncGroq:
    """Return a singleton async Groq client."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    return _client


def get_gemini_client() -> AsyncOpenAI:
    """Return a singleton async Gemini client (via OpenAI compatibility layer)."""
    global _gemini_client
    if _gemini_client is None:
        settings = get_settings()
        api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY") or ""
        _gemini_client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )
    return _gemini_client
