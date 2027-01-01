from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..services import require_anime, update_entry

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
    anime = require_anime(db, entry.anime_id)
    finished = anime.episodes and payload.progress >= anime.episodes
    status = models.LibraryStatus.completed if finished else entry.status
    return update_entry(db, entry, anime, status, payload.progress)
