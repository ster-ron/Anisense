from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/progress", tags=["progress"])


@router.patch("", response_model=schemas.LibraryOut)
def update_progress(
    payload: schemas.ProgressUpdate,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = db.first(
        models.UserAnime,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if not entry:
        raise HTTPException(404, "This anime isn't in your library yet")
    entry.progress = payload.progress
    anime = entry.anime or db.get_by_id(models.Anime, entry.anime_id)
    if anime.episodes and payload.progress >= anime.episodes:
        entry.status = models.LibraryStatus.completed
    db.save(entry)
    entry.anime = anime
    return entry
