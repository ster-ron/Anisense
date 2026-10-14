from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/episode-notes", tags=["episode-notes"])


@router.get("", response_model=List[schemas.EpisodeNoteOut])
def list_notes(
    anime_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    q = db.query(models.EpisodeNote).filter(models.EpisodeNote.user_id == user.id)
    if anime_id:
        q = q.filter(models.EpisodeNote.anime_id == anime_id)
    return q.order_by(models.EpisodeNote.episode_number).all()


@router.post("", response_model=schemas.EpisodeNoteOut)
def create_note(
    payload: schemas.EpisodeNoteIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    note = models.EpisodeNote(
        user_id=user.id,
        anime_id=payload.anime_id,
        episode_number=payload.episode_number,
        note_type=payload.note_type,
        content=payload.content,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note
