from typing import Any, Optional
from typing_extensions import TypedDict


class GraphState(TypedDict, total=False):
    """State object passed through every LangGraph node."""
    # Input (set once at entry)
    conversation_id: str
    user_id: str
    quote_id: str
    user_message: str
    model: Optional[str]

    # Phase 2: Context
    context: dict

    # Phase 3-4: LLM output + classification
    llm_response: dict
    agent_state_type: str       # ALL_CORRECT | MISSING_FIELD | MISS_MATCH | NOT_FOUND | GENERAL
    agent_state_id: str
    missing_fields: list[str]

    # Phase 5: Approval
    action_id: str | None

    # Phase 7: Summary
    assistant_message: str
    message_count: int

    # Final response
    response: dict
