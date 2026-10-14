# AniSense

A personalized anime discovery, tracking, journaling, and AI-companion platform, built from the AniSense design doc.

**Stack:** FastAPI + SQLAlchemy + PostgreSQL (backend), React + Vite + Tailwind (frontend), JWT auth, Docker Compose.

## What's implemented

- **Auth** — register/login (JWT), current-user endpoint
- **Anime catalog** — search, filter by genre/year/status, admin create
- **Library** — watching / plan-to-watch / completed / on-hold / dropped, with progress tracking
- **Ratings, favorites, watchlist**
- **Episode notes** — per-episode journaling with note types (lesson, feeling, observation, question)
- **Reflections** — post-completion synopsis, lessons learned, favorite character/moment, visibility
- **Journal** — auto-built timeline of completed anime + your notes/reflections/ratings on them
- **Onboarding preferences** — solves cold start before any ratings exist
- **Recommendation engine v1/v2** — rule-based genre weighting from ratings/favorites/completions, upgraded with TF-IDF + cosine similarity over genres/descriptions when scikit-learn is available. Built as a swappable module (`recommendation_engine.py`) so collaborative filtering or embeddings can replace it later without touching the API.
- **Elsie, the AI assistant** — intent router (recommend / notes / progress / reflection / spoiler-sensitive / general) that answers from your own records (`USER_RECORD`) vs. external knowledge (`FACT` / `EXTERNAL_INTERPRETATION`) vs. its own reasoning (`ELSIE_SYNTHESIS`), and labels every reply with its source so external info is never presented as your own history. External knowledge is a pluggable hook — wire in `ANTHROPIC_API_KEY` to enable it; otherwise Elsie says so honestly instead of making things up.

## Not yet implemented (left for the next phase, per the doc's roadmap)

Collaborative filtering / embeddings-based recommendations, full spoiler-level preferences, social/sharing features, notifications, mobile app, admin dashboard UI (the API supports admin anime-creation, there's no admin screen yet).

## Running it

**Prerequisites:** Docker + Docker Compose.

```bash
cd anisense
docker compose up --build
```

This starts:
- PostgreSQL on `localhost:5432`
- FastAPI backend on `localhost:8000` (docs at `localhost:8000/docs`)
- React frontend on `localhost:5173`

On first run, seed the catalog with demo anime so there's something to browse:

```bash
docker compose exec backend python seed.py
```

Then open `http://localhost:5173`, register an account, and go through onboarding.

### Enabling Elsie's external knowledge

By default Elsie only answers from your AniSense data (notes, progress, reflections, ratings) plus a rule-based recommender — no API key required. To let her also answer general anime-knowledge questions, add your key to `docker-compose.yml`:

```yaml
backend:
  environment:
    ANTHROPIC_API_KEY: sk-ant-...
```

### Running without Docker

Backend:
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# point DATABASE_URL at a local Postgres instance, e.g.:
export DATABASE_URL=postgresql://user:pass@localhost:5432/anisense
export SECRET_KEY=dev-secret
uvicorn app.main:app --reload
python seed.py
```

Frontend:
```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env
npm run dev
```

## Project structure

```
anisense/
  backend/
    app/
      main.py               FastAPI app + router registration
      models.py              SQLAlchemy models (all entities from the data model)
      schemas.py              Pydantic request/response schemas
      auth.py                  JWT + password hashing
      elsie.py                  Elsie's intent routing & source-tagged responses
      recommendation_engine.py   Swappable recommendation logic
      routers/                    One router per resource
    seed.py                 Demo data
    Dockerfile
  frontend/
    src/
      pages/                Dashboard, Discover, AnimeDetail, Library, Journal, Elsie, Onboarding, Auth
      components/Layout.jsx
      context/AuthContext.jsx
      api/client.js
    Dockerfile
  docker-compose.yml
```

## Notes on decisions worth knowing about

- **Migrations:** the backend calls `Base.metadata.create_all()` on startup for simplicity. Alembic is in `requirements.txt` for when you want real migrations.
- **CORS** is wide open (`*`) for local dev — tighten it before deploying anywhere public.
- **Recommendation engine** falls back gracefully: no signal yet → broad/onboarding-based picks; scikit-learn unavailable → pure rule-based genre weighting instead of TF-IDF similarity.
