from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, auth
from ..database import get_db

router = APIRouter(prefix="/journal", tags=["journal"])


@router.get("")
def get_journal(db: Session = Depends(get_db), user: models.User = Depends(auth.get_current_user)) -> List[Dict[str, Any]]:
    """
    Long-term view of the user's anime journey: completed anime, joined with
    their reflection and episode-note count, ordered by completion date.
    """
    completed = (
        db.query(models.UserAnime)
        .filter(models.UserAnime.user_id == user.id, models.UserAnime.status == models.LibraryStatus.completed)
        .order_by(models.UserAnime.completed_at.desc())
        .all()
    )

    entries = []
    for c in completed:
        reflection = (
            db.query(models.AnimeReflection)
            .filter(models.AnimeReflection.user_id == user.id, models.AnimeReflection.anime_id == c.anime_id)
            .first()
        )
        note_count = (
            db.query(models.EpisodeNote)
            .filter(models.EpisodeNote.user_id == user.id, models.EpisodeNote.anime_id == c.anime_id)
            .count()
        )
        rating = (
            db.query(models.Rating)
            .filter(models.Rating.user_id == user.id, models.Rating.anime_id == c.anime_id)
            .first()
        )
        entries.append({
            "anime_id": c.anime_id,
            "anime_title": c.anime.title,
            "completed_at": c.completed_at,
            "rating": rating.rating if rating else None,
            "episode_note_count": note_count,
            "favorite_character": reflection.favorite_character if reflection else None,
            "favorite_moment": reflection.favorite_moment if reflection else None,
            "lessons_learned": reflection.lessons_learned if reflection else None,
            "has_reflection": reflection is not None,
        })
    return entries
