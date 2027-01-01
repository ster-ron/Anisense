from typing import List, Optional
from fastapi import APIRouter, Depends

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..services import require_anime

router = APIRouter(prefix="/episode-notes", tags=["episode-notes"])


@router.get("", response_model=List[schemas.EpisodeNoteOut])
def list_notes(
    anime_id: Optional[int] = None,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    filters = {"user_id": user.id}
    if anime_id:
        filters["anime_id"] = anime_id
    return db.list(models.EpisodeNote, filters=filters, order_by="episode_number")


@router.post("", response_model=schemas.EpisodeNoteOut)
def create_note(
    payload: schemas.EpisodeNoteIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    require_anime(db, payload.anime_id)
    note = models.EpisodeNote(
        user_id=user.id,
        anime_id=payload.anime_id,
        episode_number=payload.episode_number,
        note_type=payload.note_type,
        content=payload.content,
    )
    return db.save(note)
