import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Float, Enum, UniqueConstraint
)
from sqlalchemy.orm import relationship
from .database import Base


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


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(Role), default=Role.user, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    library = relationship("UserAnime", back_populates="user", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    watchlist = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", cascade="all, delete-orphan")
    episode_notes = relationship("EpisodeNote", back_populates="user", cascade="all, delete-orphan")
    reflections = relationship("AnimeReflection", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")


class Anime(Base):
    __tablename__ = "anime"
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    episodes = Column(Integer)
    status = Column(String(50))  # airing, finished, upcoming
    release_year = Column(Integer)
    studio = Column(String(120))
    cover_image = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    genres = relationship("Genre", secondary="anime_genres", back_populates="anime")


class Genre(Base):
    __tablename__ = "genres"
    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)

    anime = relationship("Anime", secondary="anime_genres", back_populates="genres")


class AnimeGenre(Base):
    __tablename__ = "anime_genres"
    anime_id = Column(Integer, ForeignKey("anime.id"), primary_key=True)
    genre_id = Column(Integer, ForeignKey("genres.id"), primary_key=True)


class UserAnime(Base):
    __tablename__ = "user_anime"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    status = Column(Enum(LibraryStatus), default=LibraryStatus.plan_to_watch, nullable=False)
    progress = Column(Integer, default=0)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "anime_id", name="uq_user_anime"),)

    user = relationship("User", back_populates="library")
    anime = relationship("Anime")


class Rating(Base):
    __tablename__ = "ratings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "anime_id", name="uq_user_anime_rating"),)

    user = relationship("User", back_populates="ratings")
    anime = relationship("Anime")


class Favorite(Base):
    __tablename__ = "favorites"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "anime_id", name="uq_user_anime_favorite"),)

    user = relationship("User", back_populates="favorites")
    anime = relationship("Anime")


class Watchlist(Base):
    __tablename__ = "watchlists"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "anime_id", name="uq_user_anime_watchlist"),)

    user = relationship("User", back_populates="watchlist")
    anime = relationship("Anime")


class UserPreference(Base):
    __tablename__ = "user_preferences"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    preference_type = Column(String(50), nullable=False)  # genre, mood, length, story
    preference_value = Column(String(120), nullable=False)
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")


class EpisodeNote(Base):
    __tablename__ = "episode_notes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    episode_number = Column(Integer, nullable=False)
    note_type = Column(Enum(NoteType), default=NoteType.general)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="episode_notes")
    anime = relationship("Anime")


class AnimeReflection(Base):
    __tablename__ = "anime_reflections"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    synopsis = Column(Text)
    lessons_learned = Column(Text)
    personal_thoughts = Column(Text)
    favorite_character = Column(String(120))
    favorite_moment = Column(Text)
    visibility = Column(Enum(Visibility), default=Visibility.private)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "anime_id", name="uq_user_anime_reflection"),)

    user = relationship("User", back_populates="reflections")
    anime = relationship("Anime")


class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    reason = Column(Text)
    source = Column(String(50))  # rule_based, content_based, collaborative, hybrid
    score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    anime = relationship("Anime")


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), default="New conversation")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="conversations")
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"
    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, elsie
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")
