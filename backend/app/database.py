import os
from dataclasses import fields
from datetime import datetime
from enum import Enum
from functools import lru_cache
from typing import Any, Iterator, Optional, Type, TypeVar

from . import models

T = TypeVar("T")


@lru_cache(maxsize=1)
def _client():
    project_id = os.getenv("FIREBASE_PROJECT_ID", "anisense-83110")
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
    except ImportError as exc:
        raise RuntimeError("Install backend requirements to use Firebase Firestore") from exc

    try:
        app = firebase_admin.get_app()
    except ValueError:
        if os.getenv("FIRESTORE_EMULATOR_HOST"):
            app = firebase_admin.initialize_app(options={"projectId": project_id})
        else:
            service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
            if service_account_json:
                import json

                credential = credentials.Certificate(json.loads(service_account_json))
            else:
                credential = credentials.ApplicationDefault()
            app = firebase_admin.initialize_app(
                credential,
                options={"projectId": project_id},
            )
    return firestore.client(app=app)


class FirestoreStore:
    def __init__(self, client=None):
        self.client = client or _client()
        self._id_cache = {}
        self._anime_genres_cache = None
        self._genre_cache = None

    def _collection(self, model: Type[Any]) -> str:
        return models.COLLECTIONS[model]

    def _encode(self, value: Any) -> Any:
        if isinstance(value, Enum):
            return value.value
        if isinstance(value, list):
            return [self._encode(item) for item in value]
        if isinstance(value, dict):
            return {key: self._encode(item) for key, item in value.items()}
        return value

    def _serialize(self, entity: Any) -> dict:
        return {
            item.name: self._encode(getattr(entity, item.name))
            for item in fields(entity)
            if item.metadata.get("persist", True)
        }

    def _document_id(self, entity: Any) -> str:
        if isinstance(entity, models.AnimeGenre):
            return f"{entity.anime_id}_{entity.genre_id}"
        if entity.id is None:
            entity.id = self._next_id(type(entity))
        return str(entity.id)

    def _next_id(self, model: Type[Any]) -> int:
        from google.cloud.firestore_v1.transaction import transactional

        counter = self.client.collection("_anisense_metadata").document(
            f"counter_{self._collection(model)}"
        )
        transaction = self.client.transaction()

        @transactional
        def increment(tx):
            snapshot = counter.get(transaction=tx)
            next_value = (snapshot.get("value") if snapshot.exists else 0) + 1
            tx.set(counter, {"value": next_value})
            return next_value

        return increment(transaction)

    def save(self, entity: T) -> T:
        collection = self._collection(type(entity))
        document_id = self._document_id(entity)
        self.client.collection(collection).document(document_id).set(self._serialize(entity))
        return entity

    def save_many(self, entities: list[Any]) -> list[Any]:
        batch = self.client.batch()
        for entity in entities:
            collection = self._collection(type(entity))
            document_id = self._document_id(entity)
            reference = self.client.collection(collection).document(document_id)
            batch.set(reference, self._serialize(entity))
        batch.commit()
        return entities

    def delete(self, entity: Any) -> None:
        self.client.collection(self._collection(type(entity))).document(
            self._document_id(entity)
        ).delete()

    def get_by_id(self, model: Type[T], entity_id: int) -> Optional[T]:
        cache_key = (model, entity_id)
        if cache_key in self._id_cache:
            return self._id_cache[cache_key]
        snapshot = self.client.collection(self._collection(model)).document(str(entity_id)).get()
        if not snapshot.exists:
            self._id_cache[cache_key] = None
            return None
        entity = self._hydrate(model, snapshot.to_dict() or {})
        self._id_cache[cache_key] = entity
        return entity

    def list(
        self,
        model: Type[T],
        filters: Optional[dict] = None,
        order_by: Optional[str] = None,
        descending: bool = False,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> list[T]:
        from google.cloud.firestore_v1.base_query import FieldFilter

        if model is models.Anime:
            if self._genre_cache is None:
                self._genre_cache = {
                    genre.id: genre
                    for genre in self.list(models.Genre)
                }
            if self._anime_genres_cache is None:
                grouped = {}
                for link in self.list(models.AnimeGenre):
                    grouped.setdefault(link.anime_id, []).append(link)
                self._anime_genres_cache = grouped

        query = self.client.collection(self._collection(model))
        filters = filters or {}
        if filters:
            field_name, value = next(iter(filters.items()))
            query = query.where(filter=FieldFilter(field_name, "==", self._encode(value)))
        entities = []
        for snapshot in query.stream():
            data = snapshot.to_dict() or {}
            if all(self._encode(data.get(field_name)) == self._encode(value)
                   for field_name, value in filters.items()):
                entities.append(self._hydrate(model, data))
        if order_by:
            def sort_key(entity):
                value = getattr(entity, order_by)
                if isinstance(value, datetime):
                    return value.timestamp()
                return value.value if isinstance(value, Enum) else value

            # Entities without a value go last in either direction.
            missing = [item for item in entities if getattr(item, order_by) is None]
            present = [item for item in entities if getattr(item, order_by) is not None]
            entities = sorted(present, key=sort_key, reverse=descending) + missing
        return entities[offset:offset + limit if limit is not None else None]

    def first(self, model: Type[T], filters: Optional[dict] = None) -> Optional[T]:
        result = self.list(model, filters=filters, limit=1)
        return result[0] if result else None

    def count(self, model: Type[Any], filters: Optional[dict] = None) -> int:
        from google.cloud.firestore_v1.base_query import FieldFilter

        query = self.client.collection(self._collection(model))
        filters = filters or {}
        if filters:
            field_name, value = next(iter(filters.items()))
            query = query.where(filter=FieldFilter(field_name, "==", self._encode(value)))
        return sum(
            1
            for snapshot in query.stream()
            if all(
                self._encode((snapshot.to_dict() or {}).get(field_name)) == self._encode(value)
                for field_name, value in filters.items()
            )
        )

    def _hydrate(self, model: Type[T], data: dict) -> T:
        values = dict(data)
        for item in fields(model):
            if item.name not in values or values[item.name] is None:
                continue
            item_type = item.type
            if isinstance(item_type, type) and issubclass(item_type, Enum):
                value = values[item.name]
                if not isinstance(value, item_type):
                    values[item.name] = item_type(value)
            elif item_type is datetime and isinstance(values[item.name], str):
                values[item.name] = datetime.fromisoformat(values[item.name])
        entity = model(**values)
        if model is models.Anime:
            if self._anime_genres_cache is not None:
                links = self._anime_genres_cache.get(entity.id, [])
            else:
                links = self.list(models.AnimeGenre, filters={"anime_id": entity.id})
            entity.genres = [
                genre
                for link in links
                if (
                    genre := (
                        self._genre_cache.get(link.genre_id)
                        if self._genre_cache is not None
                        else self.get_by_id(models.Genre, link.genre_id)
                    )
                ) is not None
            ]
        elif model in (
            models.UserAnime,
            models.Rating,
            models.Favorite,
            models.Watchlist,
            models.EpisodeNote,
            models.AnimeReflection,
            models.Recommendation,
        ):
            entity.anime = self.get_by_id(models.Anime, entity.anime_id)
        elif model is models.Conversation:
            entity.messages = self.list(
                models.ConversationMessage,
                filters={"conversation_id": entity.id},
                order_by="id",  # a question and its reply share a timestamp
            )
        return entity


def get_db() -> Iterator[FirestoreStore]:
    yield FirestoreStore()
