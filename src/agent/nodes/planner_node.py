"""
Planner Node — Phases 2-4 of the pipeline.
1. Build context from DB
2. Call LLM with assembled prompt
3. Parse & classify the response
4. Store Agent_State to DB
"""

from src.schemas.graph_state import GraphState
from src.agent.context.context_builder import build_context
from src.agent.context.prompt_builder import build_llm_messages
from src.agent.services.llm_service import call_planner_llm
from src.db.models.agent_state import AgentState, Instruction
from src.repositories import agent_states as state_repo
from src.config.logging import get_logger

logger = get_logger(__name__)


async def planner_node(state: GraphState) -> GraphState:
    """
    Build context → Call LLM → Classify → Store state.
    """
    conversation_id = state["conversation_id"]
    user_message = state["user_message"]

    # Phase 2: Build context
    logger.info(f"[Planner] Building context for {conversation_id}")
    context = await build_context(conversation_id, user_message)

    # Phase 3: LLM call
    llm_messages = build_llm_messages(context)
    llm_response = await call_planner_llm(llm_messages, model=state.get("model"))
    logger.info(f"[Planner] LLM classified as: {llm_response.get('type')}")

    # Phase 4: Resolve old pending state if follow-up resolved it
    pending_state = context.get("pending_state")
    new_type = llm_response.get("type", "GENERAL")

    if pending_state and new_type not in ("MISSING_FIELD", "MISS_MATCH"):
        old_state_id = pending_state["state_id"]
        await state_repo.mark_state_done(old_state_id)
        logger.info(f"[Planner] Resolved pending state {old_state_id} → Done")

    # Store new Agent_State
    instruction_data = llm_response.get("instruction", {})
    agent_state = AgentState(
        conversation_id=conversation_id,
        type=new_type,
        instruction=Instruction(**instruction_data),
        missing_fields=llm_response.get("missing_fields", []),
        status=llm_response.get("status", "General"),
        assistant_message=llm_response.get("assistant_message", ""),
    )
    await state_repo.create_state(agent_state)
    logger.info(f"[Planner] Stored Agent_State {agent_state.state_id}")

    return {
        **state,
        "context": context,
        "llm_response": llm_response,
        "agent_state_type": agent_state.type,
        "agent_state_id": agent_state.state_id,
        "missing_fields": agent_state.missing_fields,
        "assistant_message": agent_state.assistant_message,
    }
