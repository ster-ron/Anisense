from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db
from ..elsie import handle_message

router = APIRouter(prefix="/elsie", tags=["elsie"])


@router.post("/chat", response_model=schemas.ElsieChatOut)
def chat(
    payload: schemas.ElsieChatIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if payload.conversation_id:
        conv = (
            db.query(models.Conversation)
            .filter(models.Conversation.id == payload.conversation_id, models.Conversation.user_id == user.id)
            .first()
        )
    else:
        conv = None

    if not conv:
        conv = models.Conversation(user_id=user.id, title=payload.message[:60])
        db.add(conv)
        db.flush()

    db.add(models.ConversationMessage(conversation_id=conv.id, role="user", content=payload.message))

    reply, source_type = handle_message(db, user, payload.message)

    db.add(models.ConversationMessage(conversation_id=conv.id, role="elsie", content=reply))
    db.commit()

    return {"conversation_id": conv.id, "reply": reply, "source_type": source_type}


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    conv = (
        db.query(models.Conversation)
        .filter(models.Conversation.id == conversation_id, models.Conversation.user_id == user.id)
        .first()
    )
    if not conv:
        return {"error": "Conversation not found"}
    return {
        "id": conv.id,
        "title": conv.title,
        "messages": [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in conv.messages],
    }
