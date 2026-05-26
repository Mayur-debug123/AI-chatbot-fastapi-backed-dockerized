from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth_dependency import get_current_user
from app.models.user_model import User
from app.schemas.conversation_schema import (
    ConversationCreate,
    ConversationCreateResponse,
    ConversationResponse,
    ConversationUpdate,
)
from app.services.conversation_service import (
    create_conversation,
    list_user_conversations,
    update_conversation_title,
    delete_conversation,
    get_owned_conversation,
)
from app.services.message_service import get_thread_messages
from app.models.message_model import Message
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/conversations", tags=["Conversations"])


class MessageResponse(BaseModel):
    id: int
    thread_id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/", response_model=ConversationCreateResponse)
def create(
    data: ConversationCreate = ConversationCreate(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv = create_conversation(db, current_user, data)
    return ConversationCreateResponse(thread_id=conv.thread_id, title=conv.title)


@router.get("/", response_model=list[ConversationResponse])
def list_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_conversations(db, current_user.id)


@router.get("/{thread_id}/messages", response_model=list[MessageResponse])
def list_messages(
    thread_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_conversation(db, thread_id, current_user.id)
    return get_thread_messages(db, thread_id)


@router.patch("/{thread_id}", response_model=ConversationResponse)
def update_title(
    thread_id: str,
    data: ConversationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_conversation_title(db, thread_id, current_user.id, data.title)


@router.delete("/{thread_id}")
def delete(
    thread_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_conversation(db, thread_id, current_user.id)
    return {"message": "Conversation deleted"}
