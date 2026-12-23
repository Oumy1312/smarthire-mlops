"""Similarité cosinus. MiniLM si demandé, sinon un encodage lexical déterministe."""

import hashlib
import math
import os
import re
from typing import Protocol

TOKEN = re.compile(r"[a-z0-9][a-z0-9.+#-]{1,}", re.IGNORECASE)


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


def cosine(left: list[float], right: list[float]) -> float:
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


class HashEmbedder:
    """Vecteurs stables, sans téléchargement. Les alias exacts restent gérés à part."""

    def __init__(self, dims: int = 64) -> None:
        self.dims = dims

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._one(text) for text in texts]

    def _one(self, text: str) -> list[float]:
        vector = [0.0] * self.dims
        tokens = TOKEN.findall(text.casefold())
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.sha256(token.encode()).digest()
            bucket = int.from_bytes(digest[:2], "big") % self.dims
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vector[bucket] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class MiniLMEmbedder:
    """paraphrase-multilingual-MiniLM-L12-v2. Chargé seulement si le paquet est installé."""

    def __init__(self) -> None:
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [vector.tolist() for vector in vectors]


_CACHED: Embedder | None = None


def embedder_name(embedder: Embedder | None = None) -> str:
    current = embedder or get_embedder()
    if isinstance(current, MiniLMEmbedder):
        return "paraphrase-multilingual-MiniLM-L12-v2"
    return "lexical"


def get_embedder() -> Embedder:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    mode = os.getenv("SMART_HIRE_EMBEDDER", "hash")
    if mode == "minilm":
        try:
            _CACHED = MiniLMEmbedder()
            return _CACHED
        except Exception:
            _CACHED = HashEmbedder()
            return _CACHED
    _CACHED = HashEmbedder()
    return _CACHED
