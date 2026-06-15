from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, Field
import uuid


class Instruction(BaseModel):
    """Structured instruction extracted by the LLM."""
    operation: str | None = None
    charge_name: str | None = None
    amount: float | None = None
    leg: str | None = None
    ratecards: str | None = None


class AgentState(BaseModel):
    """Agent state document stored in MongoDB after LLM classification."""
    state_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str
    type: Literal["MISSING_FIELD", "ALL_CORRECT", "NOT_FOUND", "GENERAL", "MISS_MATCH"]
    instruction: Instruction = Field(default_factory=Instruction)
    missing_fields: list[str] = Field(default_factory=list)
    status: Literal["Pending", "Done", "Not_Done", "General"]
    assistant_message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_doc(self) -> dict:
        """Convert to MongoDB document."""
        data = self.model_dump()
        data["_id"] = data.pop("state_id")
        return data

    @classmethod
    def from_doc(cls, doc: dict) -> "AgentState":
        """Create from MongoDB document."""
        if "_id" in doc:
            doc["state_id"] = doc.pop("_id")
        return cls(**doc)
