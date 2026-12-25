import hashlib
import math
import re
from collections.abc import Iterable

from app.config import get_settings

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_+#.-]+")


class EmbeddingService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.dimensions = 384 if not self.settings.openai_api_key else 1536
        self._client = None
        if self.settings.openai_api_key:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.settings.openai_api_key)
            except Exception:
                self._client = None

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if self._client is not None:
            try:
                return self._embed_with_openai(texts)
            except Exception:
                # Demo resilience: if credentials/network fail, keep the portal usable.
                pass
        return [self._embed_locally(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]

    def _embed_with_openai(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for batch in _batched(texts, size=80):
            response = self._client.embeddings.create(
                model=self.settings.openai_embedding_model,
                input=list(batch),
            )
            vectors.extend([item.embedding for item in response.data])
        return vectors

    def _embed_locally(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        tokens = TOKEN_PATTERN.findall(text.lower())
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


def _batched(items: list[str], size: int) -> Iterable[list[str]]:
    for index in range(0, len(items), size):
        yield items[index : index + size]


embedding_service = EmbeddingService()
