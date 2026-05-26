from sqlalchemy.orm import Session

from app.models.message_model import Message
from app.utils.constants import ROLE_ASSISTANT, ROLE_USER


def save_message_pair(
    db: Session,
    thread_id: str,
    user_content: str,
    assistant_content: str,
) -> tuple[Message, Message]:
    user_message = Message(
        thread_id=thread_id,
        role=ROLE_USER,
        content=user_content,
    )
    ai_message = Message(
        thread_id=thread_id,
        role=ROLE_ASSISTANT,
        content=assistant_content,
    )
    db.add(user_message)
    db.add(ai_message)
    db.commit()
    db.refresh(user_message)
    db.refresh(ai_message)
    return user_message, ai_message


def get_thread_messages(db: Session, thread_id: str) -> list[Message]:
    return (
        db.query(Message)
        .filter(Message.thread_id == thread_id)
        .order_by(Message.created_at.asc())
        .all()
    )
