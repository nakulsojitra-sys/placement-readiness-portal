import json
import math
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Any

from app.config import get_settings


@dataclass(frozen=True)
class VectorRecord:
    id: str
    values: list[float]
    metadata: dict[str, Any]


@dataclass(frozen=True)
class VectorMatch:
    id: str
    score: float
    metadata: dict[str, Any]


class LocalVectorStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = Lock()
        self._records: dict[str, VectorRecord] = {}
        self._load()

    def upsert(self, records: list[VectorRecord]) -> None:
        with self._lock:
            for record in records:
                self._records[record.id] = record
            self._persist()

    def query(self, vector: list[float], top_k: int = 5) -> list[VectorMatch]:
        with self._lock:
            matches = [
                VectorMatch(id=record.id, score=cosine_similarity(vector, record.values), metadata=record.metadata)
                for record in self._records.values()
            ]
        matches.sort(key=lambda match: match.score, reverse=True)
        return matches[:top_k]

    def delete_by_resource(self, resource_id: int) -> None:
        with self._lock:
            self._records = {
                record_id: record
                for record_id, record in self._records.items()
                if int(record.metadata.get("resource_id", -1)) != resource_id
            }
            self._persist()

    def _load(self) -> None:
        if not self.path.exists():
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self._records = {
            item["id"]: VectorRecord(id=item["id"], values=item["values"], metadata=item["metadata"])
            for item in data
        }

    def _persist(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [
            {"id": record.id, "values": record.values, "metadata": record.metadata}
            for record in self._records.values()
        ]
        self.path.write_text(json.dumps(payload), encoding="utf-8")


class PineconeVectorStore:
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.pinecone_api_key or not settings.pinecone_index_name:
            raise RuntimeError("Pinecone requires PINECONE_API_KEY and PINECONE_INDEX_NAME")
        from pinecone import Pinecone

        self.namespace = settings.pinecone_namespace
        self.index = Pinecone(api_key=settings.pinecone_api_key).Index(settings.pinecone_index_name)

    def upsert(self, records: list[VectorRecord]) -> None:
        self.index.upsert(
            vectors=[
                {"id": record.id, "values": record.values, "metadata": record.metadata}
                for record in records
            ],
            namespace=self.namespace,
        )

    def query(self, vector: list[float], top_k: int = 5) -> list[VectorMatch]:
        result = self.index.query(
            vector=vector,
            top_k=top_k,
            include_metadata=True,
            namespace=self.namespace,
        )
        return [
            VectorMatch(id=item["id"], score=float(item["score"]), metadata=item.get("metadata", {}))
            for item in result.get("matches", [])
        ]

    def delete_by_resource(self, resource_id: int) -> None:
        self.index.delete(filter={"resource_id": {"$eq": resource_id}}, namespace=self.namespace)


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def create_vector_store() -> LocalVectorStore | PineconeVectorStore:
    settings = get_settings()
    if settings.vector_backend == "pinecone" and settings.pinecone_api_key and settings.pinecone_index_name:
        try:
            return PineconeVectorStore()
        except Exception:
            pass
    return LocalVectorStore(settings.local_vector_path)


vector_store = create_vector_store()
