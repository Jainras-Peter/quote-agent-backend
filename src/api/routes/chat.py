"""Chat API route — POST /agent/chat"""

from fastapi import APIRouter, HTTPException
from src.schemas.chat import ChatRequest, ChatResponse
from src.repositories import conversations as conv_repo
from src.repositories import messages as msg_repo
from src.agent.graph.graph import run_agent
from src.config.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Process a user message through the agent pipeline.
    
    Flow:
    1. Get or create conversation
    2. Store user message
    3. Increment message count
    4. Run the LangGraph agent pipeline
    5. Return shaped response
    """
    try:
        logger.info(f"[Chat] Received message for conv={request.conversation_id}")

        # 1. Get or create conversation
        await conv_repo.get_or_create(
            conversation_id=request.conversation_id,
            quote_id=request.quote_id,
            user_id=request.user_id,
        )

        # 2. Store user message
        await msg_repo.add_message(
            conversation_id=request.conversation_id,
            role="user",
            content=request.message,
        )

        # 3. Increment message count (for summary interval tracking)
        await conv_repo.increment_message_count(request.conversation_id)

        # 4. Run the agent pipeline
        response = await run_agent(
            conversation_id=request.conversation_id,
            user_id=request.user_id,
            quote_id=request.quote_id,
            user_message=request.message,
        )

        logger.info(f"[Chat] Response status: {response.get('status')}")
        return ChatResponse(**response)

    except Exception as e:
        logger.error(f"[Chat] Error processing message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
