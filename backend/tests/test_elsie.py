"""What Elsie understands and answers, using the in-memory store from test_api."""
import os
import unittest
from unittest import mock

from app import models
from app.elsie import handle_message
from test_api import MemoryClient, MemoryStore

Status = models.LibraryStatus


class ElsieRuleTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("ANTHROPIC_API_KEY", None)

        self.db = MemoryStore(client=MemoryClient())
        self.user = self.db.save(models.User(username="tester"))
        self.genres = {}
        self.naruto = self.add("Naruto", 220, "Action", "Drama")
        self.death_note = self.add("Death Note", 37, "Mystery", "Thriller")
        self.steins = self.add("Steins;Gate", 24, "Sci-Fi", "Thriller")
        self.mushishi = self.add("Mushishi", 26, "Mystery", "Drama")
        self.lie = self.add("Your Lie in April", 22, "Drama", "Romance")
        self.shelve(self.steins, Status.watching, 12)
        self.shelve(self.lie, Status.completed, 0)

    def add(self, title, episodes, *genres):
        anime = self.db.save(models.Anime(title=title, episodes=episodes, studio="Studio", description="A story."))
        for name in genres:
            if name not in self.genres:
                self.genres[name] = self.db.save(models.Genre(name=name))
            self.db.save(models.AnimeGenre(anime_id=anime.id, genre_id=self.genres[name].id))
        return anime

    def shelve(self, anime, status, progress):
        self.db.save(models.UserAnime(user_id=self.user.id, anime_id=anime.id, status=status, progress=progress))

    def ask(self, message, history=None):
        return handle_message(MemoryStore(client=self.db.client), self.user, message, history=history)

    def check(self, message, *parts, source=None, history=None):
        reply, source_type = self.ask(message, history)
        for part in parts:
            self.assertIn(part, reply, message)
        if source:
            self.assertEqual(source_type, source, message)

    def test_titles_match_without_punctuation_or_with_a_typo(self):
        for message in ("where did i stop steins gate", "What episode am I on in Stiens;Gate?"):
            self.check(message, "episode 12 of 24", "12 to go", source="USER_RECORD")

    def test_death_note_is_a_title_not_a_request_for_notes(self):
        self.check("Tell me about Death Note", "37 episodes", source="FACT")
        self.check("Show my notes on Death Note", "haven't written any episode notes for Death Note")

    def test_it_refers_to_the_last_anime_mentioned(self):
        self.check("How many episodes does it have?", "Mushishi", "26 episodes",
                   history=["Tell me about Mushishi", "Mushishi\n2005"])

    def test_it_is_not_guessed_when_several_were_mentioned(self):
        self.check("What is it about?", "didn't catch", history=["- Naruto\n- Mushishi"])

    def test_shelves_and_watching(self):
        self.check("What have I completed?", "Your Lie in April", source="USER_RECORD")
        self.check("What am I watching?", "Steins;Gate: episode 12 of 24")
        self.check("Have I finished Naruto?", "isn't in your library")
        self.check("Show my watch history", "watching: 1", "completed: 1")
        self.check("What have I dropped?", "Nothing in your library")

    def test_plan_to_watch_counts_as_the_watchlist(self):
        self.shelve(self.naruto, Status.plan_to_watch, 0)
        self.check("What's on my watchlist?", "Naruto")

    def test_ratings_favorites_and_reflections(self):
        ids = {"user_id": self.user.id, "anime_id": self.lie.id}
        self.db.save(models.Rating(**ids, rating=5))
        self.db.save(models.Favorite(**ids))
        self.db.save(models.AnimeReflection(**ids, lessons_learned="Keep playing"))
        self.check("What did I rate Your Lie in April?", "5 out of 5")
        self.check("Show my favourites", "Your Lie in April")
        self.check("What did I learn from Your Lie in April?", "Keep playing")

    def test_another_users_records_stay_private(self):
        other = self.db.save(models.User(username="other"))
        self.db.save(models.EpisodeNote(user_id=other.id, anime_id=self.naruto.id, episode_number=1, content="Secret"))
        for message in ("Show my notes", "Show my notes on Naruto"):
            self.assertNotIn("Secret", self.ask(message)[0])

    def test_stats_count_a_completed_series_in_full(self):
        self.check("How many anime have I finished?", "Completed: 1", "Episodes watched: 34")

    def test_recommendations_respect_genre_length_and_similarity(self):
        reply, _ = self.ask("Recommend a short mystery")
        self.assertIn("Mushishi", reply)
        self.assertNotIn("Death Note", reply)
        reply, _ = self.ask("Recommend something like Steins;Gate")
        self.assertIn("Death Note: also Thriller", reply)
        self.assertNotIn("Naruto", reply)
        self.check("Suggest a romantic one", "nothing new", "Romance")
        self.check("Recommend something funny", "nothing new", "Comedy")

    def test_browse_by_genre(self):
        self.check("Show me sci-fi anime", "Steins;Gate", source="FACT")

    def test_small_talk_and_unknown_questions(self):
        self.check("hello", "Hi!")
        self.check("What can you do?", "Try asking")
        self.check("What is the weather?", "didn't catch", "Try asking")

    def test_endings_are_not_invented(self):
        self.check("What is the ending of Naruto?", "can't tell you how a story ends")


if __name__ == "__main__":
    unittest.main()
