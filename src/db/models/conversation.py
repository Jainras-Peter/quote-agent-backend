from datetime import datetime, timezone
from pydantic import BaseModel, Field


class Conversation(BaseModel):
    """Conversation document stored in MongoDB."""
    conversation_id: str = Field(..., description="Primary key")
    quote_id: str
    user_id: str
    summary: str = Field(default="", description="Rolling LLM-generated summary")
    message_count: int = Field(default=0, description="Total messages in conversation")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_doc(self) -> dict:
        """Convert to MongoDB document."""
        data = self.model_dump()
        data["_id"] = data.pop("conversation_id")
        return data

    @classmethod
    def from_doc(cls, doc: dict) -> "Conversation":
        """Create from MongoDB document."""
        if "_id" in doc:
            doc["conversation_id"] = doc.pop("_id")
        return cls(**doc)
