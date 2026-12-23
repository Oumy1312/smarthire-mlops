"""Score pondéré. Les compétences obligatoires pèsent plus que les souhaitées."""

import re
from dataclasses import dataclass

from app.nlp.embed import Embedder, cosine
from app.nlp.match import SkillHit
from app.nlp.textutil import sentences

DECISION_WARNING = "Outil d'aide à la décision, pas une décision de recrutement."
SCORE_THRESHOLD = 0.6
VERDICT_READY = "CV adapté, vous pouvez postuler"
VERDICT_REVISE = "CV à modifier"

WEIGHTS = {
    "technical": 0.45,
    "experience": 0.20,
    "education": 0.15,
    "soft": 0.10,
    "semantic": 0.10,
}

LEVEL_YEARS = {
    "debutant": 1,
    "intermediaire": 3,
    "confirme": 5,
    "senior": 8,
}

DEGREE_WORDS = (
    "licence",
    "master",
    "bachelor",
    "diplôme",
    "diplome",
    "doctorat",
    "certification",
    "certifié",
    "certifie",
    "bac",
    "bts",
    "dut",
    "ingénieur",
    "ingenieur",
)


@dataclass
class ScoreCard:
    score: float
    subscores: dict[str, float | None]
    effective_weights: dict[str, float]
    verdict: str
    experience_excerpt: str
    education_excerpt: str
    semantic_excerpt: str


def configured_weights(values: dict[str, float | None]) -> dict[str, float]:
    """Poids de l'entreprise, ou les poids du cahier des charges s'ils ne sont pas réglés."""
    if any(values.get(name) is None for name in WEIGHTS):
        return dict(WEIGHTS)
    raw = {name: float(values[name]) for name in WEIGHTS}
    total = sum(raw.values()) or 1.0
    return {name: round(raw[name] / total, 4) for name in WEIGHTS}


def weights_from_subscores(
    subscores: dict[str, float | None],
    base: dict[str, float] | None = None,
) -> dict[str, float]:
    table = base or WEIGHTS
    active = {name for name, value in subscores.items() if value is not None}
    total = sum(table[name] for name in active) or 1.0
    return {name: round(table[name] / total, 4) for name in active}


def aggregate_bucket(hits: list[SkillHit]) -> float | None:
    if not hits:
        return None
    total = 0.0
    weight = 0.0
    for hit in hits:
        item_weight = 2.0 if hit.kind == "obligatoire" else 1.0
        total += item_weight * hit.points
        weight += item_weight
    if weight == 0:
        return None
    return total / weight


def experience_score(level: str, text: str, sections: dict[str, str]) -> tuple[float, str]:
    blob = sections.get("experience") or text
    years = [int(value) for value in re.findall(r"(\d{1,2})\s*(?:ans|années|years)", blob, flags=re.IGNORECASE)]
    expected = LEVEL_YEARS.get(level, 3)
    if years:
        found = max(years)
        return min(1.0, found / expected), _sentence_with(blob, str(found))
    folded = blob.casefold()
    if re.search(r"\bsenior\b|\blead\b", folded):
        return (1.0 if expected <= 8 else 0.8), _sentence_with(blob, "senior")
    if "confirmé" in folded or "confirme" in folded:
        return (1.0 if expected <= 5 else 0.6), _sentence_with(blob, "confirm")
    return 0.0, ""


def education_score(description: str, text: str, sections: dict[str, str]) -> tuple[float, str]:
    blob = "\n".join(part for part in (sections.get("education", ""), sections.get("certs", "")) if part).strip()
    source = blob or text
    folded = source.casefold()
    if not any(word in folded for word in DEGREE_WORDS):
        return 0.0, ""
    excerpt = _sentence_with(source, next(word for word in DEGREE_WORDS if word in folded))
    description_tokens = set(re.findall(r"[a-zàâéèêëïîôùûç]{5,}", description.casefold()))
    education_tokens = set(re.findall(r"[a-zàâéèêëïîôùûç]{5,}", folded))
    if description_tokens & education_tokens:
        return 1.0, excerpt
    return 0.75, excerpt


def semantic_score(description: str, text: str, embedder: Embedder) -> tuple[float, str]:
    if not description.strip() or not text.strip():
        return 0.0, ""
    chunks = sentences(text) or [text]
    vectors = embedder.embed([description, text, *chunks])
    overall = max(0.0, cosine(vectors[0], vectors[1]))
    best = 0.0
    excerpt = chunks[0][:400]
    for chunk, vector in zip(chunks, vectors[2:]):
        similarity = cosine(vectors[0], vector)
        if similarity > best:
            best = similarity
            excerpt = chunk[:400]
    return overall, excerpt


def build_score(
    hits: list[SkillHit],
    *,
    level: str,
    description: str,
    text: str,
    sections: dict[str, str],
    embedder: Embedder,
    weights: dict[str, float] | None = None,
) -> ScoreCard:
    technical = aggregate_bucket([hit for hit in hits if hit.bucket == "technical"])
    soft = aggregate_bucket([hit for hit in hits if hit.bucket == "soft"])
    experience, experience_excerpt = experience_score(level, text, sections)
    education, education_excerpt = education_score(description, text, sections)
    semantic, semantic_excerpt = semantic_score(description, text, embedder)
    subscores: dict[str, float | None] = {
        "technical": technical,
        "experience": experience,
        "education": education,
        "soft": soft,
        "semantic": semantic,
    }
    active = {name: value for name, value in subscores.items() if value is not None}
    effective = weights_from_subscores(subscores, weights)
    score = sum(effective[name] * active[name] for name in active)
    missing_required = any(hit.kind == "obligatoire" and hit.status == "non_detectee" for hit in hits)
    verdict = VERDICT_READY if score > SCORE_THRESHOLD and not missing_required else VERDICT_REVISE
    return ScoreCard(
        score=round(score, 4),
        subscores=subscores,
        effective_weights=effective,
        verdict=verdict,
        experience_excerpt=experience_excerpt,
        education_excerpt=education_excerpt,
        semantic_excerpt=semantic_excerpt,
    )


def _sentence_with(text: str, needle: str) -> str:
    for sentence in sentences(text):
        if needle.casefold() in sentence.casefold():
            return sentence[:400]
    return text.strip()[:400]
