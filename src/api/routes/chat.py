"""Chat API route — POST /agent/chat"""

from fastapi import APIRouter, HTTPException
from src.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ApproveRequest,
    ApproveResponse,
    DoneRequest,
    DoneResponse,
    ChatHistoryResponse,
    MessageResponse,
)
from src.repositories import conversations as conv_repo
from src.repositories import messages as msg_repo
from src.repositories import action_history as action_repo
from src.agent.graph.graph import run_agent
from src.config.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


@router.get("/chat", response_model=ChatHistoryResponse)
async def get_chat_history(conversation_id: str) -> ChatHistoryResponse:
    """
    Fetch all chat messages for a conversation, oldest first.
    If there is a pending action waiting for approval, enrich the last assistant message.
    """
    try:
        logger.info(f"[ChatHistory] Fetching history for conv={conversation_id}")
        
        # 1. Fetch messages
        messages = await msg_repo.get_all_messages(conversation_id)
        
        # 2. Map messages to MessageResponse
        response_messages = []
        for msg in messages:
            response_messages.append(MessageResponse(
                role=msg.role,
                content=msg.content
            ))
            
        # 3. Check for any pending action waiting for approval
        last_action = await action_repo.get_last_action(conversation_id)
        if last_action and last_action.status in ("waiting_for_approval", "pending"):
            # Find the last assistant message
            for msg in reversed(response_messages):
                if msg.role == "assistant":
                    msg.action_id = last_action.action_id
                    msg.action = {
                        "operation": last_action.operation,
                        "charge_name": last_action.instruction.charge_name,
                        "amount": last_action.instruction.amount,
                        "basis": last_action.instruction.basis,
                        "leg": last_action.instruction.leg,
                        "ratecards": last_action.instruction.ratecards,
                    }
                    msg.approvedState = "pending"
                    break
                    
        return ChatHistoryResponse(status="success", messages=response_messages)
        
    except Exception as e:
        logger.error(f"[ChatHistory] Error fetching chat history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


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
            model=request.model,
        )

        logger.info(f"[Chat] Response status: {response.get('status')}")
        return ChatResponse(**response)

    except Exception as e:
        logger.error(f"[Chat] Error processing message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/approval", response_model=ApproveResponse)
async def approve(request: ApproveRequest) -> ApproveResponse:
    """Approve or cancel a pending action. Execute tool if approved."""
    try:
        conversation_id = request.get_conversation_id()
        decision = request.get_decision()
        action_id = request.action_id

        logger.info(f"[Approve] decision={decision} action={action_id} conv={conversation_id}")

        # Get action history
        action = await action_repo.get_action(action_id)
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")

        if decision == "approve":
            # Update action status to completed
            await action_repo.update_action_status(action_id, status="approved")

            # Execute tool to build command envelope
            from src.agent.tools.registry import execute_tool
            instruction_dict = action.instruction.model_dump()
            command = execute_tool(action.operation, instruction_dict)

            return ApproveResponse(
                status="approved",
                conversation_id=conversation_id,
                action_id=action_id,
                message=f"Action approved. Executing operation {action.operation}.",
                command=command,
            )
        else:
            # Update status to cancelled
            await action_repo.update_action_status(action_id, status="cancelled")
            return ApproveResponse(
                status="cancelled",
                conversation_id=conversation_id,
                action_id=action_id,
                message=f"I cancelled the {action.operation} operation.",
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Approve] Error processing approval: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/done", response_model=DoneResponse)
async def done(request: DoneRequest) -> DoneResponse:
    """Record execution completion and summary."""
    try:
        conversation_id = request.get_conversation_id()
        action_id = request.action_id
        execute_status = request.execute_status
        execute_summary = request.execute_summary

        logger.info(f"[Done] action={action_id} status={execute_status} conv={conversation_id}")

        # Update action history DB
        status_val = "completed" if execute_status in ("done", "completed") else "failed"
        await action_repo.update_action_status(
            action_id=action_id,
            status=status_val,
            execute_status=execute_status,
            execute_summary=execute_summary,
        )

        # Store execution summary in messages so the LLM remembers it
        await msg_repo.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=execute_summary,
        )

        return DoneResponse(
            status="success",
            conversation_id=conversation_id,
            action_id=action_id,
            message=execute_summary,
        )

    except Exception as e:
        logger.error(f"[Done] Error logging execution completion: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

