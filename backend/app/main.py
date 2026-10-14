from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import (
    auth, anime, library, ratings, favorites, watchlist, progress,
    episode_notes, reflections, journal, recommendations, elsie,
    preferences, search,
)

app = FastAPI(
    title="AniSense API",
    description="Personalized anime discovery, tracking, journaling & AI assistance platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # For a real project, use Alembic migrations instead of create_all.
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


for r in (auth, anime, library, ratings, favorites, watchlist, progress,
          episode_notes, reflections, journal, recommendations, elsie,
          preferences, search):
    app.include_router(r.router)
