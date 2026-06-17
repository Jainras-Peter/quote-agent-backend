from src.config.mongo import get_database
from src.db.models.message import Message


COLLECTION = "messages"


async def add_message(conversation_id: str, role: str, content: str) -> Message:
    """Store a new message."""
    db = get_database()
    msg = Message(conversation_id=conversation_id, role=role, content=content)
    await db[COLLECTION].insert_one(msg.to_doc())
    return msg


async def get_recent(conversation_id: str, limit: int = 5) -> list[Message]:
    """Fetch the most recent N messages for a conversation, oldest first."""
    db = get_database()
    cursor = db[COLLECTION].find(
        {"conversation_id": conversation_id}
    ).sort("created_at", -1).limit(limit)
    docs = await cursor.to_list(length=limit)
    messages = [Message.from_doc(doc) for doc in docs]
    messages.reverse()  # oldest first for LLM context
    return messages


async def get_all_messages(conversation_id: str) -> list[Message]:
    """Fetch all messages for a conversation, oldest first (chronological order)."""
    db = get_database()
    cursor = db[COLLECTION].find({"conversation_id": conversation_id}).sort("created_at", 1)
    docs = await cursor.to_list(length=None)
    return [Message.from_doc(doc) for doc in docs]


async def get_message_count(conversation_id: str) -> int:
    """Return total message count for a conversation."""
    db = get_database()
    return await db[COLLECTION].count_documents({"conversation_id": conversation_id})
