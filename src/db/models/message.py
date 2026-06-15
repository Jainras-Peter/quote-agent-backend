from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field
import uuid


class Message(BaseModel):
    """Message document stored in MongoDB."""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_doc(self) -> dict:
        """Convert to MongoDB document."""
        data = self.model_dump()
        data["_id"] = data.pop("message_id")
        return data

    @classmethod
    def from_doc(cls, doc: dict) -> "Message":
        """Create from MongoDB document."""
        if "_id" in doc:
            doc["message_id"] = doc.pop("_id")
        return cls(**doc)
