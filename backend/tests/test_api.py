"""API regression tests. They run against an in-memory Firestore stand-in."""
import copy
import unittest
from datetime import datetime
from unittest import mock

from fastapi.testclient import TestClient

from app import elsie, models
from app.database import FirestoreStore, get_db
from app.main import app
from app.recommendation_engine import recommend_for_user


class MemorySnapshot:
    def __init__(self, data):
        self.exists = data is not None
        self._data = data

    def to_dict(self):
        return copy.deepcopy(self._data)


class MemoryDocument:
    def __init__(self, documents, document_id):
        self._documents = documents
        self._id = document_id

    def get(self):
        return MemorySnapshot(self._documents.get(self._id))

    def set(self, data):
        self._documents[self._id] = copy.deepcopy(data)

    def delete(self):
        self._documents.pop(self._id, None)


class MemoryQuery:
    def __init__(self, documents, conditions=()):
        self._documents = documents
        self._conditions = conditions

    def document(self, document_id):
        return MemoryDocument(self._documents, document_id)

    def where(self, filter):
        return MemoryQuery(self._documents, (*self._conditions, (filter.field_path, filter.value)))

    def stream(self):
        # Firestore orders by document ID as text, so "10" comes before "9".
        for document_id in sorted(self._documents):
            data = self._documents[document_id]
            if all(data.get(name) == value for name, value in self._conditions):
                yield MemorySnapshot(data)


class MemoryBatch:
    def set(self, reference, data):
        reference.set(data)

    def commit(self):
        pass


class MemoryClient:
    def __init__(self):
        self.collections = {}

    def collection(self, name):
        return MemoryQuery(self.collections.setdefault(name, {}))

    def batch(self):
        return MemoryBatch()


class MemoryStore(FirestoreStore):
    """The real store, minus the counter transaction that needs a live client."""

    def _next_id(self, model):
        documents = self.client.collections.get(self._collection(model), {})
        return max((int(key) for key in documents), default=0) + 1


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.memory = MemoryClient()
        self.db = MemoryStore(client=self.memory)
        self.user = self.db.save(models.User(username="tester", email="tester@example.com", firebase_uid="uid-1"))
        action = self.db.save(models.Genre(name="Action"))
        drama = self.db.save(models.Genre(name="Drama"))
        self.naruto = self.add_anime("Naruto", 3, action)
        self.death_note = self.add_anime("Death Note", 37, drama)
        self.bleach = self.add_anime("Bleach", 366, action)

        self.claims = {"uid": "uid-1", "email": "tester@example.com", "email_verified": False}
        patcher = mock.patch("firebase_admin.auth.verify_id_token", side_effect=lambda token: self.claims)
        patcher.start()
        self.addCleanup(patcher.stop)

        app.dependency_overrides[get_db] = lambda: MemoryStore(client=self.memory)
        self.addCleanup(app.dependency_overrides.clear)
        self.api = TestClient(app, headers={"Authorization": "Bearer token"}, raise_server_exceptions=False)

    def add_anime(self, title, episodes, genre):
        anime = self.db.save(models.Anime(title=title, episodes=episodes))
        self.db.save(models.AnimeGenre(anime_id=anime.id, genre_id=genre.id))
        return anime

    def add_to_library(self, anime, **fields):
        response = self.api.post("/library", json={"anime_id": anime.id, "status": "watching", **fields})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()


class LibraryTests(ApiTestCase):
    def test_invalid_status_is_rejected_and_library_still_loads(self):
        response = self.api.post("/library", json={"anime_id": self.naruto.id, "status": "nonsense"})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(self.api.get("/library").status_code, 200)

    def test_progress_can_be_reset_to_zero(self):
        self.add_to_library(self.naruto, progress=2)
        self.assertEqual(self.add_to_library(self.naruto, progress=0)["progress"], 0)

    def test_omitted_progress_is_kept(self):
        entry = self.add_to_library(self.naruto, progress=2)
        response = self.api.patch(f"/library/{entry['id']}", json={"anime_id": self.naruto.id, "status": "on_hold"})
        self.assertEqual(response.json()["progress"], 2)

    def test_finishing_the_last_episode_sets_completion_date(self):
        self.add_to_library(self.naruto, progress=2)
        entry = self.api.patch("/progress", json={"anime_id": self.naruto.id, "progress": 3}).json()
        self.assertEqual(entry["status"], "completed")
        self.assertIsNotNone(entry["completed_at"])
        self.assertIsNotNone(self.api.get("/journal").json()[0]["completed_at"])

    def test_saving_a_completed_entry_again_keeps_its_completion_date(self):
        first = self.add_to_library(self.naruto, status="completed")
        second = self.add_to_library(self.naruto, status="completed")
        self.assertEqual(first["completed_at"][:26], second["completed_at"][:26])

    def test_progress_stays_within_the_episode_count(self):
        self.add_to_library(self.naruto)
        response = self.api.patch("/progress", json={"anime_id": self.naruto.id, "progress": 99})
        self.assertEqual(response.json()["progress"], 3)
        response = self.api.patch("/progress", json={"anime_id": self.naruto.id, "progress": -1})
        self.assertEqual(response.status_code, 422)

    def test_journal_lists_entries_without_a_date_last(self):
        completed = models.LibraryStatus.completed
        self.db.save(models.UserAnime(user_id=self.user.id, anime_id=self.naruto.id, status=completed))
        self.db.save(models.UserAnime(user_id=self.user.id, anime_id=self.bleach.id, status=completed,
                                      completed_at=datetime(2026, 1, 1)))
        titles = [entry["anime_title"] for entry in self.api.get("/journal").json()]
        self.assertEqual(titles, ["Bleach", "Naruto"])


class CollectionTests(ApiTestCase):
    def test_favorite_and_watchlist_can_be_added(self):
        for path in ("/favorites", "/watchlist"):
            with self.subTest(path=path):
                response = self.api.post(path, json={"anime_id": self.naruto.id})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()["anime"]["title"], "Naruto")

    def test_unknown_anime_is_rejected(self):
        payloads = {
            "/favorites": {},
            "/watchlist": {},
            "/ratings": {"rating": 5},
            "/episode-notes": {"episode_number": 1, "content": "text"},
            "/reflections": {},
        }
        for path, extra in payloads.items():
            with self.subTest(path=path):
                response = self.api.post(path, json={"anime_id": 999, **extra})
                self.assertEqual(response.status_code, 404)

    def test_invalid_note_type_and_visibility_are_rejected(self):
        note = {"anime_id": self.naruto.id, "episode_number": 1, "content": "text", "note_type": "nonsense"}
        self.assertEqual(self.api.post("/episode-notes", json=note).status_code, 422)
        reflection = {"anime_id": self.naruto.id, "visibility": "nonsense"}
        self.assertEqual(self.api.post("/reflections", json=reflection).status_code, 422)

    def test_repeating_onboarding_does_not_duplicate_preferences(self):
        payload = [{"preference_type": "genre", "preference_value": "Action", "weight": 1.5}]
        self.api.post("/preferences", json=payload)
        self.api.post("/preferences", json=payload)
        self.assertEqual(len(self.api.get("/preferences").json()), 1)

    def test_negative_paging_is_rejected(self):
        self.assertEqual(self.api.get("/anime?offset=-1").status_code, 422)
        self.assertEqual(self.api.get("/recommendations?limit=-1").status_code, 422)


class RecommendationTests(ApiTestCase):
    def test_disliked_genre_is_not_described_as_liked(self):
        self.db.save(models.Rating(user_id=self.user.id, anime_id=self.naruto.id, rating=1))
        results = recommend_for_user(self.db, self.user)
        bleach = next(item for item in results if item["anime"].title == "Bleach")
        self.assertNotIn("responded well", bleach["reason"])

    def test_rating_for_a_missing_anime_does_not_crash(self):
        self.db.save(models.Rating(user_id=self.user.id, anime_id=999, rating=5))
        self.assertEqual(self.api.get("/recommendations").status_code, 200)


class ElsieTests(ApiTestCase):
    def ask(self, message, conversation_id=None):
        response = self.api.post("/elsie/chat", json={"message": message, "conversation_id": conversation_id})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_death_note_question_is_not_treated_as_a_spoiler(self):
        for message in ("Tell me about Death Note", "Is it still trending?", "Is it about his studies?"):
            with self.subTest(message=message):
                self.assertNotIn("spoilers", self.ask(message)["reply"])

    def test_repeating_a_spoiler_question_answers_it(self):
        with (mock.patch.object(elsie, "fetch_external_knowledge", return_value=("The answer.", "FACT")),
              mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test"})):
            first = self.ask("What is the ending of Naruto?")
            self.assertIn("spoilers", first["reply"])
            second = self.ask("What is the ending of Naruto?", first["conversation_id"])
        self.assertEqual(second["reply"], "The answer.")

    def test_notes_show_a_readable_type(self):
        self.db.save(models.EpisodeNote(user_id=self.user.id, anime_id=self.naruto.id, episode_number=1,
                                        note_type=models.NoteType.lesson, content="Keep going"))
        self.assertIn("(lesson)", self.ask("Show my notes on Naruto")["reply"])

    def test_watchlist_question_uses_the_users_records(self):
        self.db.save(models.Watchlist(user_id=self.user.id, anime_id=self.bleach.id))
        reply = self.ask("What is on my watchlist?")
        self.assertIn("Bleach", reply["reply"])
        self.assertEqual(reply["source_type"], "USER_RECORD")

    def test_messages_stay_in_order_past_ten(self):
        conversation_id = None
        for number in range(6):
            conversation_id = self.ask(f"recommend {number}", conversation_id)["conversation_id"]
        messages = self.api.get(f"/elsie/conversations/{conversation_id}").json()["messages"]
        self.assertEqual([item["role"] for item in messages], ["user", "elsie"] * 6)

    def test_missing_conversation_is_a_404(self):
        self.assertEqual(self.api.get("/elsie/conversations/999").status_code, 404)


class AuthTests(ApiTestCase):
    def sign_in_as(self, email, verified):
        self.claims = {"uid": "uid-new", "email": email, "email_verified": verified}

    def test_unverified_email_cannot_take_over_an_old_account(self):
        self.db.save(models.User(username="boss", email="Boss@example.com", role=models.Role.admin))
        self.sign_in_as("boss@example.com", verified=False)
        self.assertEqual(self.api.get("/auth/me").status_code, 401)
        response = self.api.post("/auth/firebase-profile", json={"username": "intruder"})
        self.assertEqual(response.status_code, 403)

    def test_verified_email_links_an_old_account(self):
        self.db.save(models.User(username="boss", email="Boss@example.com"))
        self.sign_in_as("boss@example.com", verified=True)
        self.assertEqual(self.api.get("/auth/me").json()["username"], "boss")

    def test_new_unverified_user_can_create_a_profile(self):
        self.sign_in_as("new@example.com", verified=False)
        response = self.api.post("/auth/firebase-profile", json={"username": "newcomer"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.api.get("/auth/me").json()["username"], "newcomer")

    def test_password_login_for_a_firebase_account_is_a_401(self):
        response = self.api.post("/auth/login", json={"username": "tester", "password": "anything"})
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
