from typing import Any, Optional
from pydantic import BaseModel, Field


# ── Request ──

class ChatRequest(BaseModel):
    conversation_id: str
    user_id: str
    message: str
    quote_id: str
    model: Optional[str] = None


class ApproveRequest(BaseModel):
    action_id: str
    conversation_id: str | None = None
    conv_id: str | None = None
    decision: str | None = None
    user_msg: str | None = None

    def get_conversation_id(self) -> str:
        return self.conversation_id or self.conv_id or ""

    def get_decision(self) -> str:
        val = self.decision or self.user_msg or ""
        val_lower = val.lower()
        if "approve" in val_lower or "yes" in val_lower or val_lower == "approved":
            return "approve"
        return "cancel"


# ── Response building blocks ──

class ActionPayload(BaseModel):
    operation: str
    charge_name: str | None = None
    amount: float | None = None
    basis: str | None = None
    leg: str | None = None
    ratecards: str | None = None


class MessageResponse(BaseModel):
    role: str
    content: str
    action_id: str | None = None
    action: ActionPayload | None = None
    approvedState: str | None = None
    executionStatus: str | None = None


class ChatHistoryResponse(BaseModel):
    status: str
    messages: list[MessageResponse]


class ChatResponse(BaseModel):
    """Unified response that covers all 4 response types."""
    status: str  # approval_required | pending | general | not_done
    message: str
    conversation_id: str

    # Only for approval_required
    action: ActionPayload | None = None
    action_id: str | None = None

    # Only for pending (missing fields)
    missing_fields: list[str] | None = None
    current_state: dict | None = None


# ── Approve / Done Schemas ──

class ApproveResponse(BaseModel):
    status: str  # "approved" or "cancelled"
    conversation_id: str
    action_id: str
    message: str
    command: dict | None = None


class DoneRequest(BaseModel):
    action_id: str
    conversation_id: str | None = None
    conv_id: str | None = None
    execute_status: str  # "done" or "error"
    execute_summary: str

    def get_conversation_id(self) -> str:
        return self.conversation_id or self.conv_id or ""


class DoneResponse(BaseModel):
    status: str  # "success"
    conversation_id: str
    action_id: str
    message: str

