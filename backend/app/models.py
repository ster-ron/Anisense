import enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


class LibraryStatus(str, enum.Enum):
    watching = "watching"
    completed = "completed"
    plan_to_watch = "plan_to_watch"
    on_hold = "on_hold"
    dropped = "dropped"


class NoteType(str, enum.Enum):
    lesson = "lesson"
    feeling = "feeling"
    observation = "observation"
    question = "question"
    general = "general"


class Visibility(str, enum.Enum):
    private = "private"
    friends = "friends"
    public = "public"


class Role(str, enum.Enum):
    user = "user"
    admin = "admin"


@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    email: str = ""
    password_hash: str = ""
    firebase_uid: str = ""
    role: Role = Role.user
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Genre:
    id: Optional[int] = None
    name: str = ""


@dataclass
class Anime:
    id: Optional[int] = None
    title: str = ""
    description: Optional[str] = None
    episodes: Optional[int] = None
    status: Optional[str] = None
    release_year: Optional[int] = None
    studio: Optional[str] = None
    cover_image: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    genres: list[Genre] = field(default_factory=list, metadata={"persist": False})


@dataclass
class AnimeGenre:
    anime_id: int = 0
    genre_id: int = 0


@dataclass
class UserAnime:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    status: LibraryStatus = LibraryStatus.plan_to_watch
    progress: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    updated_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class Rating:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    rating: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class Favorite:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class Watchlist:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class UserPreference:
    id: Optional[int] = None
    user_id: int = 0
    preference_type: str = ""
    preference_value: str = ""
    weight: float = 1.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EpisodeNote:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    episode_number: int = 0
    note_type: NoteType = NoteType.general
    content: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class AnimeReflection:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    synopsis: Optional[str] = None
    lessons_learned: Optional[str] = None
    personal_thoughts: Optional[str] = None
    favorite_character: Optional[str] = None
    favorite_moment: Optional[str] = None
    visibility: Visibility = Visibility.private
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class Recommendation:
    id: Optional[int] = None
    user_id: int = 0
    anime_id: int = 0
    reason: Optional[str] = None
    source: Optional[str] = None
    score: Optional[float] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    anime: Optional[Anime] = field(default=None, metadata={"persist": False})


@dataclass
class Conversation:
    id: Optional[int] = None
    user_id: int = 0
    title: str = "New conversation"
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    messages: list["ConversationMessage"] = field(default_factory=list, metadata={"persist": False})


@dataclass
class ConversationMessage:
    id: Optional[int] = None
    conversation_id: int = 0
    role: str = ""
    content: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)


COLLECTIONS = {
    User: "users",
    Anime: "anime",
    Genre: "genres",
    AnimeGenre: "anime_genres",
    UserAnime: "user_anime",
    Rating: "ratings",
    Favorite: "favorites",
    Watchlist: "watchlists",
    UserPreference: "user_preferences",
    EpisodeNote: "episode_notes",
    AnimeReflection: "anime_reflections",
    Recommendation: "recommendations",
    Conversation: "conversations",
    ConversationMessage: "conversation_messages",
}
