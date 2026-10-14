"""Seed the database with a handful of demo anime so the app is usable immediately."""
from app.database import SessionLocal, Base, engine
from app import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()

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

genre_cache = {}

def get_genre(name):
    if name not in genre_cache:
        g = db.query(models.Genre).filter(models.Genre.name == name).first()
        if not g:
            g = models.Genre(name=name)
            db.add(g)
            db.flush()
        genre_cache[name] = g
    return genre_cache[name]

for entry in DEMO_ANIME:
    if db.query(models.Anime).filter(models.Anime.title == entry["title"]).first():
        continue
    anime = models.Anime(
        title=entry["title"], description=entry["description"], episodes=entry["episodes"],
        status=entry["status"], release_year=entry["release_year"], studio=entry["studio"],
    )
    for gname in entry["genres"]:
        anime.genres.append(get_genre(gname))
    db.add(anime)

db.commit()
print(f"Seeded {len(DEMO_ANIME)} demo anime.")
db.close()
