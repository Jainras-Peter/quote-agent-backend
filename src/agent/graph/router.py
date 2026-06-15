"""Conditional edge routing for the LangGraph."""

from src.schemas.graph_state import GraphState


def route_after_planner(state: GraphState) -> str:
    """
    Route based on the LLM classification:
    - ALL_CORRECT → approval_node (create action, ask for approval)
    - Everything else → summary_node (respond directly)
    """
    agent_type = state.get("agent_state_type", "GENERAL")

    if agent_type == "ALL_CORRECT":
        return "approval_node"
    else:
        return "summary_node"
