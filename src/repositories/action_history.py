from src.config.mongo import get_database
from src.db.models.action_history import ActionHistory


COLLECTION = "action_history"


async def create_action(action: ActionHistory) -> ActionHistory:
    """Insert a new action history document."""
    db = get_database()
    await db[COLLECTION].insert_one(action.to_doc())
    return action


async def get_last_action(conversation_id: str) -> ActionHistory | None:
    """Get the most recent action for a conversation (for undo context)."""
    db = get_database()
    doc = await db[COLLECTION].find_one(
        {"conversation_id": conversation_id},
        sort=[("created_at", -1)],
    )
    return ActionHistory.from_doc(doc) if doc else None


async def get_action(action_id: str) -> ActionHistory | None:
    """Get an action by action_id."""
    db = get_database()
    doc = await db[COLLECTION].find_one({"_id": action_id})
    return ActionHistory.from_doc(doc) if doc else None


async def update_action_status(action_id: str, status: str, execute_status: str | None = None, execute_summary: str | None = None) -> None:
    """Update action status (for approve/cancel flow — used later)."""
    db = get_database()
    update: dict = {"status": status}
    if execute_status:
        update["execute_status"] = execute_status
    if execute_summary:
        update["execute_summary"] = execute_summary
    await db[COLLECTION].update_one({"_id": action_id}, {"$set": update})
