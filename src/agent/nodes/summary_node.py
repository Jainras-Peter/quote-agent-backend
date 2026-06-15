"""
Summary Node — Phase 7 of the pipeline.
- Stores the assistant message to DB
- Every N messages, updates the rolling conversation summary
- Builds the final response if not already set (non-approval paths)
"""

from src.schemas.graph_state import GraphState
from src.config.settings import get_settings
from src.config.logging import get_logger
from src.repositories import messages as msg_repo
from src.repositories import conversations as conv_repo
from src.agent.context.message_loader import load_messages
from src.agent.context.summary_loader import load_summary
from src.agent.prompts.summary_prompt import get_summary_prompt
from src.agent.services.llm_service import call_summary_llm

logger = get_logger(__name__)


async def summary_node(state: GraphState) -> GraphState:
    """
    Store assistant message → conditionally update summary → build final response.
    """
    conversation_id = state["conversation_id"]
    assistant_message = state.get("assistant_message", "")
    agent_state_type = state.get("agent_state_type", "GENERAL")

    # Store assistant message in DB
    await msg_repo.add_message(conversation_id, "assistant", assistant_message)
    logger.info(f"[Summary] Stored assistant message for {conversation_id}")

    # Increment message count and check if summary update is needed
    new_count = await conv_repo.increment_message_count(conversation_id)
    settings = get_settings()

    # Update summary every N messages (counting the user msg stored earlier too)
    if new_count > 0 and new_count % settings.SUMMARY_UPDATE_INTERVAL == 0:
        logger.info(f"[Summary] Updating summary at message #{new_count}")
        existing_summary = await load_summary(conversation_id)
        recent = await load_messages(conversation_id)
        prompt = get_summary_prompt(existing_summary, recent)
        new_summary = await call_summary_llm(prompt)
        await conv_repo.update_summary(conversation_id, new_summary)
        logger.info(f"[Summary] Summary updated: {new_summary[:100]}")

    # Build final response for non-approval paths (approval_node already set response)
    if "response" not in state or state.get("response") is None:
        llm_response = state.get("llm_response", {})
        instruction = llm_response.get("instruction", {})

        if agent_state_type == "MISSING_FIELD" or agent_state_type == "MISS_MATCH":
            response = {
                "status": "pending",
                "message": assistant_message,
                "missing_fields": state.get("missing_fields", []),
                "current_state": {
                    "operation": instruction.get("operation"),
                    "charge_name": instruction.get("charge_name"),
                    "amount": instruction.get("amount"),
                    "leg": instruction.get("leg"),
                    "ratecards": instruction.get("ratecards"),
                },
                "conversation_id": conversation_id,
            }
        elif agent_state_type == "NOT_FOUND":
            response = {
                "status": "not_done",
                "message": assistant_message,
                "conversation_id": conversation_id,
            }
        else:  # GENERAL
            response = {
                "status": "general",
                "message": assistant_message,
                "conversation_id": conversation_id,
            }

        return {**state, "response": response}

    return state
