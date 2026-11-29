"""Seed Cloud Firestore with a handful of demo anime."""
from app import models
from app.database import FirestoreStore


DEMO_ANIME = [
    dict(title="Naruto", description="A young ninja seeks recognition and dreams of becoming Hokage.",
         episodes=220, status="finished", release_year=2002, studio="Studio Pierrot",
         genres=["Action", "Adventure", "Drama"]),
    dict(title="Death Note", description="A student gains a notebook that can kill anyone whose name is written in it.",
         episodes=37, status="finished", release_year=2006, studio="Madhouse",
         genres=["Mystery", "Psychological", "Thriller"]),
    dict(title="Attack on Titan", description="Humanity fights for survival against man-eating giants.",
         episodes=87, status="finished", release_year=2013, studio="Wit Studio / MAPPA",
         genres=["Action", "Drama", "Fantasy"]),
    dict(title="Demon Slayer", description="A boy becomes a demon slayer to save his sister and avenge his family.",
         episodes=55, status="airing", release_year=2019, studio="ufotable",
         genres=["Action", "Fantasy", "Drama"]),
    dict(title="Vinland Saga", description="A young Viking seeks revenge amid war, then questions the meaning of violence.",
         episodes=48, status="airing", release_year=2019, studio="Wit Studio",
         genres=["Action", "Drama", "Historical"]),
    dict(title="Your Lie in April", description="A piano prodigy rediscovers music and life through a free-spirited violinist.",
         episodes=22, status="finished", release_year=2014, studio="A-1 Pictures",
         genres=["Drama", "Romance", "Psychological"]),
    dict(title="Steins;Gate", description="A self-proclaimed mad scientist discovers a way to send messages to the past.",
         episodes=24, status="finished", release_year=2011, studio="White Fox",
         genres=["Sci-Fi", "Psychological", "Thriller"]),
    dict(title="Mushishi", description="A wandering expert deals with supernatural creatures called Mushi.",
         episodes=26, status="finished", release_year=2005, studio="Artland",
         genres=["Mystery", "Drama", "Fantasy"]),
]


def main():
    db = FirestoreStore()
    existing_titles = {anime.title.casefold() for anime in db.list(models.Anime)}
    genres_by_name = {
        genre.name.casefold(): genre for genre in db.list(models.Genre)
    }

    seeded = 0
    for data in DEMO_ANIME:
        if data["title"].casefold() in existing_titles:
            continue
        anime = models.Anime(
            title=data["title"],
            description=data["description"],
            episodes=data["episodes"],
            status=data["status"],
            release_year=data["release_year"],
            studio=data["studio"],
        )
        db.save(anime)
        for name in data["genres"]:
            genre = genres_by_name.get(name.casefold())
            if genre is None:
                genre = db.save(models.Genre(name=name))
                genres_by_name[name.casefold()] = genre
            db.save(models.AnimeGenre(anime_id=anime.id, genre_id=genre.id))
        existing_titles.add(anime.title.casefold())
        seeded += 1

    print(f"Seeded {seeded} demo anime into Cloud Firestore.")


if __name__ == "__main__":
    main()
