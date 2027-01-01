from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/anime", tags=["anime"])


@router.get("", response_model=List[schemas.AnimeOut])
def list_anime(
    q: Optional[str] = None,
    genre: Optional[str] = None,
    year: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: FirestoreStore = Depends(get_db),
):
    anime_items = db.list(models.Anime)
    if q:
        anime_items = [anime for anime in anime_items if q.casefold() in anime.title.casefold()]
    if year:
        anime_items = [anime for anime in anime_items if anime.release_year == year]
    if status:
        anime_items = [anime for anime in anime_items if anime.status == status]
    if genre:
        anime_items = [
            anime for anime in anime_items
            if any(item.name.casefold() == genre.casefold() for item in anime.genres)
        ]
    anime_items.sort(key=lambda anime: anime.title.casefold())
    return anime_items[offset:offset + limit]


@router.get("/{anime_id}", response_model=schemas.AnimeOut)
def get_anime(anime_id: int, db: FirestoreStore = Depends(get_db)):
    anime = db.get_by_id(models.Anime, anime_id)
    if not anime:
        raise HTTPException(404, "I couldn't find an anime matching that title.")
    return anime


@router.post("", response_model=schemas.AnimeOut)
def create_anime(
    payload: schemas.AnimeCreate,
    db: FirestoreStore = Depends(get_db),
    admin: models.User = Depends(auth.require_admin),
):
    anime = models.Anime(
        title=payload.title,
        description=payload.description,
        episodes=payload.episodes,
        status=payload.status,
        release_year=payload.release_year,
        studio=payload.studio,
        cover_image=payload.cover_image,
    )
    db.save(anime)
    for name in payload.genre_names:
        genre = next(
            (item for item in db.list(models.Genre) if item.name.casefold() == name.casefold()),
            None,
        )
        if not genre:
            genre = models.Genre(name=name)
            db.save(genre)
        db.save(models.AnimeGenre(anime_id=anime.id, genre_id=genre.id))
    return db.get_by_id(models.Anime, anime.id)
