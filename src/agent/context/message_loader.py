"""Load recent messages from DB for LLM context."""

from src.config.settings import get_settings
from src.repositories import messages as msg_repo


async def load_messages(conversation_id: str) -> list[dict]:
    """Fetch last N messages formatted for the LLM."""
    settings = get_settings()
    messages = await msg_repo.get_recent(
        conversation_id, limit=settings.MESSAGE_HISTORY_LIMIT
    )
    return [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ]
