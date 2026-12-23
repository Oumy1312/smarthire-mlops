"""Trois statuts : présente, équivalente (cosinus > 0,75), non détectée."""

import re
from dataclasses import dataclass

from app.nlp.embed import Embedder, cosine
from app.nlp.extract import skill_bucket
from app.nlp.lexicon import ALIASES, RELATED, display_name, fold, resolve_key
from app.nlp.textutil import sentences

EQUIVALENT_THRESHOLD = 0.75
STATUS_LABELS = {
    "presente": "présente",
    "equivalente": "équivalente",
    "non_detectee": "non détectée",
}


@dataclass
class SkillHit:
    label: str
    kind: str
    bucket: str
    status: str
    points: float
    similarity: float
    excerpt: str


def equivalent_points(similarity: float) -> float:
    """0,5 au seuil, 0,8 quand la similarité vaut 1."""
    span = (min(1.0, similarity) - EQUIVALENT_THRESHOLD) / (1 - EQUIVALENT_THRESHOLD)
    return round(0.5 + 0.3 * max(0.0, span), 4)


def match_requirements(
    requirements: list[tuple[str, str]],
    text: str,
    cv_skills: list[str],
    embedder: Embedder,
) -> list[SkillHit]:
    hits: list[SkillHit] = []
    skill_keys = {resolve_key(skill) or fold(skill) for skill in cv_skills}
    chunks = sentences(text) or ([text] if text else [])
    for label, kind in requirements:
        hits.append(_one(label, kind, text, skill_keys, chunks, embedder))
    return hits


def _one(
    label: str,
    kind: str,
    text: str,
    skill_keys: set[str],
    chunks: list[str],
    embedder: Embedder,
) -> SkillHit:
    key = resolve_key(label)
    bucket = skill_bucket(label)
    shown = display_name(key) if key else label.strip()
    if _exact(key, label, skill_keys, text):
        return SkillHit(shown, kind, bucket, "presente", 1.0, 1.0, _excerpt_for(label, key, chunks))
    if key and RELATED.get(key, set()) & skill_keys:
        return SkillHit(shown, kind, bucket, "equivalente", equivalent_points(0.8), 0.8, _excerpt_for_related(key, chunks))
    similarity, excerpt = _closest(shown, chunks, embedder)
    if similarity > EQUIVALENT_THRESHOLD:
        return SkillHit(shown, kind, bucket, "equivalente", equivalent_points(similarity), similarity, excerpt[:400])
    return SkillHit(shown, kind, bucket, "non_detectee", 0.0, similarity, "")


def _exact(key: str | None, label: str, skill_keys: set[str], text: str) -> bool:
    folded = fold(text)
    if key and key in skill_keys:
        return True
    if re.search(rf"(?<![\w.]){re.escape(fold(label))}(?!\w)", folded):
        return True
    if key:
        for alias, target in ALIASES.items():
            if target == key and re.search(rf"(?<![\w.]){re.escape(alias)}(?!\w)", folded):
                return True
    return False


def _excerpt_for(label: str, key: str | None, chunks: list[str]) -> str:
    needles = {fold(label)}
    if key:
        needles.add(key)
        needles.update(alias for alias, target in ALIASES.items() if target == key)
    for chunk in chunks:
        folded = fold(chunk)
        if any(re.search(rf"(?<![\w.]){re.escape(needle)}(?!\w)", folded) for needle in needles):
            return chunk[:400]
    return ""


def _excerpt_for_related(key: str, chunks: list[str]) -> str:
    # Le nom le plus long d'abord : « JavaScript » est cité avant le simple voisin « Next.js ».
    for related in sorted(RELATED.get(key, set()), key=len, reverse=True):
        excerpt = _excerpt_for(related, related, chunks)
        if excerpt:
            return excerpt
    return ""


def _closest(label: str, chunks: list[str], embedder: Embedder) -> tuple[float, str]:
    usable = [chunk for chunk in chunks if chunk.strip()]
    if not usable:
        return 0.0, ""
    vectors = embedder.embed([label, *usable])
    base = vectors[0]
    best = 0.0
    excerpt = ""
    for chunk, vector in zip(usable, vectors[1:]):
        similarity = cosine(base, vector)
        if similarity > best:
            best = similarity
            excerpt = chunk
    return best, excerpt
