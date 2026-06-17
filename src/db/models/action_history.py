from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, Field
import uuid


class ActionInstruction(BaseModel):
    """Instruction payload for an approved action."""
    charge_name: str | None = None
    amount: float | None = None
    basis: str | None = None
    leg: str | None = None
    ratecards: str | None = None


class ActionHistory(BaseModel):
    """Action history document — created when state is ALL_CORRECT and approval is required."""
    action_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str
    state_id: str
    operation: str
    instruction: ActionInstruction
    approval_required: bool = True
    status: Literal["waiting_for_approval", "pending", "completed", "cancelled", "approved", "failed"] = "waiting_for_approval"
    execute_status: Literal["pending", "completed", "failed", "done", "error"] = "pending"
    execute_summary: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_doc(self) -> dict:
        """Convert to MongoDB document."""
        data = self.model_dump()
        data["_id"] = data.pop("action_id")
        return data

    @classmethod
    def from_doc(cls, doc: dict) -> "ActionHistory":
        """Create from MongoDB document."""
        if "_id" in doc:
            doc["action_id"] = doc.pop("_id")
        return cls(**doc)
