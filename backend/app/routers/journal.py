from typing import List, Dict, Any
from fastapi import APIRouter, Depends

from .. import models, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/journal", tags=["journal"])


@router.get("")
def get_journal(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)) -> List[Dict[str, Any]]:
    """
    Long-term view of the user's anime journey: completed anime, joined with
    their reflection and episode-note count, ordered by completion date.
    """
    completed = db.list(
        models.UserAnime,
        filters={"user_id": user.id, "status": models.LibraryStatus.completed},
        order_by="completed_at",
        descending=True,
    )

    entries = []
    for c in completed:
        reflection = db.first(
            models.AnimeReflection,
            {"user_id": user.id, "anime_id": c.anime_id},
        )
        note_count = db.count(
            models.EpisodeNote,
            {"user_id": user.id, "anime_id": c.anime_id},
        )
        rating = db.first(
            models.Rating,
            {"user_id": user.id, "anime_id": c.anime_id},
        )
        entries.append({
            "anime_id": c.anime_id,
            "anime_title": c.anime.title if c.anime else "",
            "completed_at": c.completed_at,
            "rating": rating.rating if rating else None,
            "episode_note_count": note_count,
            "favorite_character": reflection.favorite_character if reflection else None,
            "favorite_moment": reflection.favorite_moment if reflection else None,
            "lessons_learned": reflection.lessons_learned if reflection else None,
            "has_reflection": reflection is not None,
        })
    return entries
