from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict, Field

from .models import LibraryStatus, NoteType, Visibility


# ---------- Auth / Users ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class FirebaseProfileCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    role: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Anime ----------
class GenreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class AnimeCreate(BaseModel):
    title: str
    description: Optional[str] = None
    episodes: Optional[int] = None
    status: Optional[str] = None
    release_year: Optional[int] = None
    studio: Optional[str] = None
    cover_image: Optional[str] = None
    genre_names: List[str] = []


class AnimeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: Optional[str] = None
    episodes: Optional[int] = None
    status: Optional[str] = None
    release_year: Optional[int] = None
    studio: Optional[str] = None
    cover_image: Optional[str] = None
    genres: List[GenreOut] = []


# ---------- Library ----------
class LibraryUpsert(BaseModel):
    anime_id: int
    status: LibraryStatus
    progress: Optional[int] = Field(default=None, ge=0)


class LibraryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    status: str
    progress: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    updated_at: datetime
    anime: AnimeOut


# ---------- Ratings / Favorites / Watchlist ----------
class RatingIn(BaseModel):
    anime_id: int
    rating: int


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    rating: int
    updated_at: datetime


class FavoriteIn(BaseModel):
    anime_id: int


class FavoriteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    anime: AnimeOut
    created_at: datetime


class WatchlistIn(BaseModel):
    anime_id: int


class WatchlistOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    anime: AnimeOut
    created_at: datetime


# ---------- Progress ----------
class ProgressUpdate(BaseModel):
    anime_id: int
    progress: int = Field(ge=0)


# ---------- Preferences (onboarding) ----------
class PreferenceIn(BaseModel):
    preference_type: str
    preference_value: str
    weight: Optional[float] = 1.0


# ---------- Episode Notes ----------
class EpisodeNoteIn(BaseModel):
    anime_id: int
    episode_number: int = Field(ge=0)
    note_type: NoteType = NoteType.general
    content: str


class EpisodeNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    episode_number: int
    note_type: str
    content: str
    created_at: datetime


# ---------- Reflections ----------
class ReflectionIn(BaseModel):
    anime_id: int
    synopsis: Optional[str] = None
    lessons_learned: Optional[str] = None
    personal_thoughts: Optional[str] = None
    favorite_character: Optional[str] = None
    favorite_moment: Optional[str] = None
    visibility: Visibility = Visibility.private


class ReflectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    synopsis: Optional[str] = None
    lessons_learned: Optional[str] = None
    personal_thoughts: Optional[str] = None
    favorite_character: Optional[str] = None
    favorite_moment: Optional[str] = None
    visibility: str
    created_at: datetime


# ---------- Recommendations ----------
class RecommendationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    anime_id: int
    anime: AnimeOut
    reason: Optional[str] = None
    source: Optional[str] = None
    score: Optional[float] = None


# ---------- Elsie ----------
class ElsieChatIn(BaseModel):
    conversation_id: Optional[int] = None
    message: str


class ElsieChatOut(BaseModel):
    conversation_id: int
    reply: str
    source_type: str  # FACT, USER_RECORD, EXTERNAL_INTERPRETATION, ELSIE_SYNTHESIS
