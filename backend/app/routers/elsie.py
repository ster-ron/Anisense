from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..elsie import handle_message

router = APIRouter(prefix="/elsie", tags=["elsie"])


@router.post("/chat", response_model=schemas.ElsieChatOut)
def chat(
    payload: schemas.ElsieChatIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if payload.conversation_id:
        conv = db.get_by_id(models.Conversation, payload.conversation_id)
        if conv and conv.user_id != user.id:
            conv = None
    else:
        conv = None

    if not conv:
        conv = models.Conversation(user_id=user.id, title=payload.message[:60])
        db.save(conv)

    # Asking the same question again confirms that spoilers are fine.
    previous = next((m.content for m in reversed(conv.messages) if m.role == "user"), None)
    reply, source_type = handle_message(
        db,
        user,
        payload.message,
        spoilers_ok=previous == payload.message,
        history=[m.content for m in conv.messages],
    )

    now = datetime.utcnow()
    conv.updated_at = now
    db.save(conv)
    db.save_many([
        models.ConversationMessage(
            conversation_id=conv.id,
            role="user",
            content=payload.message,
            created_at=now,
        ),
        models.ConversationMessage(
            conversation_id=conv.id,
            role="elsie",
            content=reply,
            created_at=now,
        ),
    ])

    return {"conversation_id": conv.id, "reply": reply, "source_type": source_type}


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    conv = db.get_by_id(models.Conversation, conversation_id)
    if not conv or conv.user_id != user.id:
        raise HTTPException(404, "Conversation not found")
    return {
        "id": conv.id,
        "title": conv.title,
        "messages": [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in conv.messages],
    }
