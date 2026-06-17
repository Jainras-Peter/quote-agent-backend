"""
Compile the LangGraph and expose the run_agent entry point.

Graph structure:
    planner_node → [router] → approval_node → summary_node → END
                            → summary_node → END
"""

from langgraph.graph import StateGraph, END
from src.schemas.graph_state import GraphState
from src.agent.nodes.planner_node import planner_node
from src.agent.nodes.approval_node import approval_node
from src.agent.nodes.summary_node import summary_node
from src.agent.graph.router import route_after_planner
from src.config.logging import get_logger

logger = get_logger(__name__)


def build_graph() -> StateGraph:
    """Build and compile the agent graph."""
    graph = StateGraph(GraphState)

    # Add nodes
    graph.add_node("planner_node", planner_node)
    graph.add_node("approval_node", approval_node)
    graph.add_node("summary_node", summary_node)

    # Set entry point
    graph.set_entry_point("planner_node")

    # Conditional edge after planner
    graph.add_conditional_edges(
        "planner_node",
        route_after_planner,
        {
            "approval_node": "approval_node",
            "summary_node": "summary_node",
        },
    )

    # Approval always flows to summary
    graph.add_edge("approval_node", "summary_node")

    # Summary is the final node
    graph.add_edge("summary_node", END)

    return graph.compile()


# Compile once at import
_compiled_graph = None


def get_compiled_graph():
    """Get or create the compiled graph (singleton)."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
        logger.info(" LangGraph compiled successfully")
    return _compiled_graph


async def run_agent(
    conversation_id: str,
    user_id: str,
    quote_id: str,
    user_message: str,
    model: str | None = None,
) -> dict:
    """
    Entry point: run the full agent pipeline for a user message.
    Returns the final response dict.
    """
    graph = get_compiled_graph()

    initial_state: GraphState = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "quote_id": quote_id,
        "user_message": user_message,
        "model": model,
    }

    logger.info(f"[Agent] Running pipeline for {conversation_id}")
    result = await graph.ainvoke(initial_state)
    logger.info(f"[Agent] Pipeline complete. Status: {result.get('response', {}).get('status')}")

    return result.get("response", {
        "status": "general",
        "message": "Something went wrong. Please try again.",
        "conversation_id": conversation_id,
    })
