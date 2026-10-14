from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/progress", tags=["progress"])


@router.patch("", response_model=schemas.LibraryOut)
def update_progress(
    payload: schemas.ProgressUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.UserAnime)
        .filter(models.UserAnime.user_id == user.id, models.UserAnime.anime_id == payload.anime_id)
        .first()
    )
    if not entry:
        raise HTTPException(404, "This anime isn't in your library yet")
    entry.progress = payload.progress
    if entry.anime.episodes and payload.progress >= entry.anime.episodes:
        entry.status = models.LibraryStatus.completed
    db.commit()
    db.refresh(entry)
    return entry
