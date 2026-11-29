import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.database import _client
TABLES = {
    "users": "users",
    "anime": "anime",
    "genres": "genres",
    "anime_genres": "anime_genres",
    "user_anime": "user_anime",
    "ratings": "ratings",
    "favorites": "favorites",
    "watchlists": "watchlists",
    "user_preferences": "user_preferences",
    "episode_notes": "episode_notes",
    "anime_reflections": "anime_reflections",
    "recommendations": "recommendations",
    "conversations": "conversations",
    "conversation_messages": "conversation_messages",
}


def _convert_row(row):
    converted = {}
    for key, value in row.items():
        if value is not None and key.endswith("_at"):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            converted[key] = parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        else:
            converted[key] = value
    return converted


def _document_id(collection, data):
    if collection == "anime_genres":
        return f"{data['anime_id']}_{data['genre_id']}"
    return str(data["id"])


def migrate(sqlite_path: Path) -> dict[str, int]:
    if not sqlite_path.is_file():
        raise FileNotFoundError(f"SQLite database not found: {sqlite_path}")

    client = _client()
    connection = sqlite3.connect(str(sqlite_path))
    connection.row_factory = sqlite3.Row
    pending = []
    counters = {}
    counts = {}

    try:
        for table, collection in TABLES.items():
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                (table,),
            ).fetchone()
            if not exists:
                counts[collection] = 0
                continue
            rows = connection.execute(f'SELECT * FROM "{table}"').fetchall()
            counts[collection] = len(rows)
            for row in rows:
                data = _convert_row(dict(row))
                document_id = _document_id(collection, data)
                pending.append((collection, document_id, data))
                if "id" in data:
                    counters[collection] = max(counters.get(collection, 0), int(data["id"]))
    finally:
        connection.close()

    to_write = []
    for collection, document_id, data in pending:
        reference = client.collection(collection).document(document_id)
        snapshot = reference.get()
        if snapshot.exists:
            if snapshot.to_dict() != data:
                raise ValueError(
                    f"Firestore document {collection}/{document_id} already exists with different data"
                )
        else:
            to_write.append((reference, data))

    for start in range(0, len(to_write), 450):
        batch = client.batch()
        for reference, data in to_write[start:start + 450]:
            batch.set(reference, data)
        batch.commit()

    for collection, value in counters.items():
        reference = client.collection("_anisense_metadata").document(f"counter_{collection}")
        snapshot = reference.get()
        existing_value = snapshot.get("value") if snapshot.exists else 0
        reference.set({"value": max(value, existing_value)})

    return counts


def main():
    parser = argparse.ArgumentParser(description="Copy AniSense SQLite data into Cloud Firestore.")
    parser.add_argument(
        "--sqlite",
        type=Path,
        default=Path(__file__).with_name("anisense.db"),
        help="Path to the existing SQLite database (default: backend/anisense.db)",
    )
    args = parser.parse_args()

    counts = migrate(args.sqlite)
    print("Firestore import complete:")
    for collection, count in counts.items():
        print(f"  {collection}: {count} records")


if __name__ == "__main__":
    main()
