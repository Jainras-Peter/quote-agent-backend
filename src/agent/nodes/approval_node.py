"""
Approval Node — Phase 5 of the pipeline.
Only runs when agent_state_type == ALL_CORRECT.
Creates an Action_History record and returns approval response.
"""

from src.schemas.graph_state import GraphState
from src.db.models.action_history import ActionHistory, ActionInstruction
from src.repositories import action_history as action_repo
from src.config.logging import get_logger

logger = get_logger(__name__)


async def approval_node(state: GraphState) -> GraphState:
    """
    Create an Action_History record for the ALL_CORRECT state.
    Sets status to 'waiting_for_approval'.
    """
    llm_response = state["llm_response"]
    instruction = llm_response.get("instruction", {})

    action = ActionHistory(
        conversation_id=state["conversation_id"],
        state_id=state["agent_state_id"],
        operation=instruction.get("operation", ""),
        instruction=ActionInstruction(
            charge_name=instruction.get("charge_name"),
            amount=instruction.get("amount"),
            basis=instruction.get("basis"),
            leg=instruction.get("leg"),
            ratecards=instruction.get("ratecards"),
        ),
        approval_required=True,
        status="waiting_for_approval",
        execute_status="pending",
    )
    await action_repo.create_action(action)
    logger.info(f"[Approval] Created Action_History {action.action_id} for {state['conversation_id']}")
 
    # Build the approval response
    response = {
        "status": "approval_required",
        "message": state["assistant_message"],
        "action": {
            "operation": instruction.get("operation"),
            "charge_name": instruction.get("charge_name"),
            "amount": instruction.get("amount"),
            "basis": instruction.get("basis"),
            "leg": instruction.get("leg"),
            "ratecards": instruction.get("ratecards"),
        },
        "action_id": action.action_id,
        "conversation_id": state["conversation_id"],
    }

    return {
        **state,
        "action_id": action.action_id,
        "response": response,
    }
