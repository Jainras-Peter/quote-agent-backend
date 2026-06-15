from groq import AsyncGroq
from src.config.settings import get_settings

_client: AsyncGroq | None = None


def get_llm_client() -> AsyncGroq:
    """Return a singleton async Groq client."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    return _client
