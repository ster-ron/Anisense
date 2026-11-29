import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from app import models
from app.database import FirestoreStore


class FakeClient:
    def collection(self, name):
        return FakeCollection(name)

    def batch(self):
        return FakeBatch()


class FakeReference:
    def __init__(self):
        self.exists = False
        self.value = None

    def get(self, *args, **kwargs):
        return self

    def set(self, value):
        self.value = value

    def to_dict(self):
        return self.value


class FakeCollection:
    def __init__(self, name):
        self.name = name

    def document(self, document_id):
        return FakeReference()


class FakeBatch:
    def set(self, reference, data):
        reference.set(data)

    def commit(self):
        pass


class FirestoreStoreTests(unittest.TestCase):
    def test_hydrates_enum_and_datetime_values(self):
        store = FirestoreStore(client=FakeClient())
        user = store._hydrate(
            models.User,
            {
                "id": 7,
                "username": "tester",
                "email": "tester@example.com",
                "password_hash": "hash",
                "role": "admin",
                "created_at": "2026-11-29T06:51:27+03:00",
                "updated_at": "2026-11-29T06:51:27+03:00",
            },
        )

        self.assertIs(user.role, models.Role.admin)
        self.assertIsInstance(user.created_at, datetime)

    def test_migration_skips_missing_sqlite_tables(self):
        import migrate_sqlite_to_firestore as migration

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "partial.db"
            connection = sqlite3.connect(path)
            connection.execute(
                "CREATE TABLE users ("
                "id INTEGER PRIMARY KEY, username TEXT, email TEXT, "
                "password_hash TEXT, role TEXT, created_at TEXT, updated_at TEXT"
                ")"
            )
            connection.commit()
            connection.close()

            migration._client = lambda: FakeClient()
            counts = migration.migrate(path)

            self.assertEqual(counts["users"], 0)
            self.assertTrue(all(count == 0 for count in counts.values()))


if __name__ == "__main__":
    unittest.main()
