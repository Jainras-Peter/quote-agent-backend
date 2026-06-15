from typing import Any, Optional
from pydantic import BaseModel, Field


# ── Request ──

class ChatRequest(BaseModel):
    conversation_id: str
    user_id: str
    message: str
    quote_id: str


class ApproveRequest(BaseModel):
    action_id: str
    conversation_id: str
    decision: str  # "approve" or "cancel"


# ── Response building blocks ──

class ActionPayload(BaseModel):
    operation: str
    charge_name: str | None = None
    amount: float | None = None
    leg: str | None = None
    ratecards: str | None = None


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
