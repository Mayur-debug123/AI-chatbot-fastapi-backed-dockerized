from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ConversationCreate(BaseModel):
    title: Optional[str] = "New Chat"


class ConversationResponse(BaseModel):
    id: int
    thread_id: str
    user_id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ConversationCreateResponse(BaseModel):
    thread_id: str
    title: str


class ConversationUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
