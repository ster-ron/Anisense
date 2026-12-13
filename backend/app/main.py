from fastapi import FastAPI
import os
from fastapi.middleware.cors import CORSMiddleware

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

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "*").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/health")
def health():
    return {"status": "ok"}


for r in (auth, anime, library, ratings, favorites, watchlist, progress,
          episode_notes, reflections, journal, recommendations, elsie,
          preferences, search):
    app.include_router(r.router)
