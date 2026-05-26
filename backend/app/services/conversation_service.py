import uuid
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.conversation_model import Conversation
from app.models.user_model import User
from app.schemas.conversation_schema import ConversationCreate


def create_conversation(
    db: Session,
    user: User,
    data: ConversationCreate | None = None,
) -> Conversation:
    title = (data.title if data else None) or "New Chat"
    conversation = Conversation(
        thread_id=str(uuid.uuid4()),
        user_id=user.id,
        title=title,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def list_user_conversations(db: Session, user_id: int) -> list[Conversation]:
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def get_owned_conversation(
    db: Session,
    thread_id: str,
    user_id: int,
) -> Conversation:
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.thread_id == thread_id,
            Conversation.user_id == user_id,
        )
        .first()
    )
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unauthorized thread access",
        )
    return conversation


def update_conversation_title(
    db: Session,
    thread_id: str,
    user_id: int,
    title: str,
) -> Conversation:
    conversation = get_owned_conversation(db, thread_id, user_id)
    conversation.title = title
    conversation.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(conversation)
    return conversation


def delete_conversation(db: Session, thread_id: str, user_id: int) -> None:
    conversation = get_owned_conversation(db, thread_id, user_id)
    db.delete(conversation)
    db.commit()
