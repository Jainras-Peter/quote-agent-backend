"""Build the full context object fed into the LLM every turn."""

from src.agent.context.summary_loader import load_summary
from src.agent.context.message_loader import load_messages
from src.agent.tools.registry import TOOL_REGISTRY, MASTER_DATA
from src.repositories import agent_states as state_repo
from src.repositories import action_history as action_repo


async def build_context(conversation_id: str, current_message: str) -> dict:
    """
    Assemble the complete context for the LLM:
    - summary
    - recent messages
    - pending state (if any)
    - last action (for undo)
    - master data
    - available tools
    - current message
    """
    # Load from DB in parallel-safe order
    summary = await load_summary(conversation_id)
    recent_messages = await load_messages(conversation_id)
    pending_state = await state_repo.get_pending_state(conversation_id)
    last_action = await action_repo.get_last_action(conversation_id)

    # Format pending state for prompt
    pending_state_data = None
    if pending_state:
        pending_state_data = {
            "conversation_id": conversation_id,
            "state_id": pending_state.state_id,
            "pending_action": {
                "type": pending_state.type,
                "missing_fields": pending_state.missing_fields,
                "instruction": pending_state.instruction.model_dump(),
                "status": pending_state.status,
            },
        }

    # Format last action for undo context
    last_action_data = None
    if last_action:
        last_action_data = {
            "action_id": last_action.action_id,
            "conversation_id": last_action.conversation_id,
            "state_id": last_action.state_id,
            "operation": last_action.operation,
            "instruction": last_action.instruction.model_dump(),
            "approval_required": last_action.approval_required,
            "status": last_action.status,
            "execute_status": last_action.execute_status,
            "execute_summary": last_action.execute_summary,
        }

    return {
        "summary": summary,
        "recent_messages": recent_messages,
        "pending_state": pending_state_data,
        "last_action": last_action_data,
        "master_data": MASTER_DATA,
        "available_tools": TOOL_REGISTRY,
        "current_message": current_message,
    }
