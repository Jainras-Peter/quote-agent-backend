"""Load conversation summary from DB."""

from src.repositories import conversations as conv_repo


async def load_summary(conversation_id: str) -> str:
    """Fetch the rolling summary for a conversation."""
    conv = await conv_repo.get_conversation(conversation_id)
    if conv and conv.summary:
        return conv.summary
    return ""
