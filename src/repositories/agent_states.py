from src.config.mongo import get_database
from src.db.models.agent_state import AgentState


COLLECTION = "agent_states"


async def create_state(state: AgentState) -> AgentState:
    """Insert a new agent state document."""
    db = get_database()
    await db[COLLECTION].insert_one(state.to_doc())
    return state


async def get_pending_state(conversation_id: str) -> AgentState | None:
    """Get the most recent Pending state for follow-up context."""
    db = get_database()
    doc = await db[COLLECTION].find_one(
        {
            "conversation_id": conversation_id,
            "status": {"$in": ["Pending", "Not_Done"]},
        },
        sort=[("created_at", -1)],
    )
    return AgentState.from_doc(doc) if doc else None


async def mark_state_done(state_id: str) -> None:
    """Mark a pending state as Done (used when follow-up resolves it)."""
    db = get_database()
    await db[COLLECTION].update_one(
        {"_id": state_id},
        {"$set": {"status": "Done"}},
    )
