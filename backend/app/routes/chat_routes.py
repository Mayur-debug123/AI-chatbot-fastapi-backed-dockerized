from datetime import datetime

from fastapi import APIRouter, Depends
from langchain_core.messages import HumanMessage
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth_dependency import get_current_user
from app.graph.builder import chatbot
from app.models.user_model import User
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.conversation_service import get_owned_conversation
from app.services.message_service import save_message_pair

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = get_owned_conversation(db, data.thread_id, current_user.id)

    config = {"configurable": {"thread_id": data.thread_id}}
    response = chatbot.invoke(
        {
            "messages": [HumanMessage(content=data.message)],
            "thread_id": data.thread_id,
        },
        config=config,
    )

    final_message = response["messages"][-1]
    content = getattr(final_message, "content", str(final_message))

    save_message_pair(db, data.thread_id, data.message, content)

    conversation.updated_at = datetime.utcnow()
    db.commit()

    return ChatResponse(response=content, thread_id=data.thread_id)
