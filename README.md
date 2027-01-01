# AniSense

A personalized anime discovery, tracking, journaling, and AI-companion platform, built from the AniSense design doc.

**Stack:** FastAPI + Firebase Cloud Firestore (backend), React + Vite + Tailwind (frontend), JWT auth, Docker Compose.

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
- **Elsie, the assistant** — rule-based, no AI or API key needed. She recognizes anime titles (including typos), follows up on "it", and answers from your library, notes, reflections, ratings and the catalog. She can recommend by genre, mood, length or similarity. Every reply is labelled with its source. An optional external-knowledge hook answers other questions only if `ANTHROPIC_API_KEY` is set.

## Not yet implemented (left for the next phase, per the doc's roadmap)

Collaborative filtering / embeddings-based recommendations, full spoiler-level preferences, social/sharing features, notifications, mobile app, admin dashboard UI (the API supports admin anime-creation, there's no admin screen yet).

## Running it

**Prerequisites:** A Firebase project with Cloud Firestore enabled. The configured project is `anisense-83110`.

The backend uses the Firebase Admin SDK with Google Application Default Credentials. For local development, set `GOOGLE_APPLICATION_CREDENTIALS` to a service-account JSON file stored outside this repository. Do not commit or paste the key. Alternatively, configure Google Application Default Credentials using the Google Cloud CLI.

PowerShell example:
```powershell
$env:FIREBASE_PROJECT_ID = "anisense-83110"
$env:GOOGLE_APPLICATION_CREDENTIALS = "C:\secure\firebase-service-account.json"
```

Migrate the existing local SQLite database before running the new backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python migrate_sqlite_to_firestore.py
```

The migration preserves existing numeric IDs and refuses to overwrite a Firestore document whose contents differ. It can be rerun safely when the imported documents are unchanged.

Start the backend and frontend in separate terminals:

```powershell
cd backend
uvicorn app.main:app --reload
```

```powershell
cd frontend
npm install
npm run dev
```

The API docs are at `http://localhost:8000/docs`; open `http://localhost:5173` for the frontend.

To run with Docker Compose, set `FIREBASE_PROJECT_ID` and `FIREBASE_SERVICE_ACCOUNT_FILE` in the shell before `docker compose up --build`. The service-account file remains mounted read-only and must not be added to the repository.

### Allow public AniSense accounts

Others can create and use their own AniSense accounts without being added to your Firebase project.

1. In Firebase Console, open **Authentication → Sign-in method** and enable **Email/Password**.
2. Under **Authentication → Settings → Authorized domains**, add the deployed frontend domain.
3. Configure the frontend with the Firebase web app values for `anisense-83110`.
4. Deploy the backend with Firebase Admin credentials and set `ALLOWED_ORIGINS` to the exact frontend origin(s).
5. Deploy `firestore.rules` with `firebase deploy --only firestore:rules`.

The default rules allow public reads for the anime catalog and deny direct browser access to user data. The FastAPI backend uses Firebase Admin credentials and remains responsible for account-owned records.

Accounts that existed before Firebase sign-in are linked by email, and only once that email is verified in Firebase. AniSense doesn't send verification emails yet.

**Forgot password** uses Firebase's own reset email and page. Edit the sender name and wording in Firebase Console under **Authentication → Templates → Password reset**.

### Enabling Elsie's external knowledge

By default Elsie only answers from your AniSense data (notes, progress, reflections, ratings) plus a rule-based recommender — no API key required. To let her also answer general anime-knowledge questions, add your key to `docker-compose.yml`:

```yaml
backend:
  environment:
    ANTHROPIC_API_KEY: sk-ant-...
```

## Project structure

```
anisense/
  backend/
    app/
      main.py               FastAPI app + router registration
      models.py              Firestore document models
      schemas.py              Pydantic request/response schemas
      auth.py                  JWT + password hashing
      elsie.py                  Elsie's intent routing & source-tagged responses
      elsie_intents.py          How Elsie reads a message
      elsie_replies.py          Elsie's answers from records and catalog
      recommendation_engine.py   Swappable recommendation logic
      routers/                    One router per resource
    seed.py                 Firestore demo data
    migrate_sqlite_to_firestore.py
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

- **Data storage:** user and catalog records are stored in Firestore collections. The one-time SQLite importer is `backend/migrate_sqlite_to_firestore.py`.
- **CORS** is wide open (`*`) for local dev — tighten it before deploying anywhere public.
- **Recommendation engine** falls back gracefully: no signal yet → broad/onboarding-based picks; scikit-learn unavailable → pure rule-based genre weighting instead of TF-IDF similarity.
