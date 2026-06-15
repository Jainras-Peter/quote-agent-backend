from datetime import datetime, timezone
from src.config.mongo import get_database
from src.db.models.conversation import Conversation


COLLECTION = "conversations"


async def get_or_create(conversation_id: str, quote_id: str, user_id: str) -> Conversation:
    """Load an existing conversation or create a new one."""
    db = get_database()
    doc = await db[COLLECTION].find_one({"_id": conversation_id})
    if doc:
        return Conversation.from_doc(doc)

    conversation = Conversation(
        conversation_id=conversation_id,
        quote_id=quote_id,
        user_id=user_id,
    )
    await db[COLLECTION].insert_one(conversation.to_doc())
    return conversation


async def update_summary(conversation_id: str, summary: str) -> None:
    """Update the rolling summary for a conversation."""
    db = get_database()
    await db[COLLECTION].update_one(
        {"_id": conversation_id},
        {"$set": {"summary": summary, "updated_at": datetime.now(timezone.utc)}},
    )


async def increment_message_count(conversation_id: str) -> int:
    """Increment message count and return the new value."""
    db = get_database()
    result = await db[COLLECTION].find_one_and_update(
        {"_id": conversation_id},
        {
            "$inc": {"message_count": 1},
            "$set": {"updated_at": datetime.now(timezone.utc)},
        },
        return_document=True,
    )
    return result["message_count"] if result else 0


async def get_conversation(conversation_id: str) -> Conversation | None:
    """Load a conversation by ID."""
    db = get_database()
    doc = await db[COLLECTION].find_one({"_id": conversation_id})
    return Conversation.from_doc(doc) if doc else None
