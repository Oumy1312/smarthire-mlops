"""Questions d'entretien à partir du CV et des écarts. Aucune expérience inventée."""

from dataclasses import dataclass

from app.nlp.anonymize import contains_sensitive
from app.nlp.match import SkillHit
from app.nlp.score import ScoreCard

MAX_QUESTIONS = 8
TARGET_QUESTIONS = 5


@dataclass
class DraftQuestion:
    text: str
    basis: str
    category: str
    justification: str


def build_questions(
    hits: list[SkillHit],
    card: ScoreCard,
    full_name: str,
    description: str = "",
) -> list[DraftQuestion]:
    drafted: list[DraftQuestion] = []
    for hit in [item for item in hits if item.kind != "critere" and item.status == "presente" and item.excerpt][:2]:
        drafted.append(
            DraftQuestion(
                f"Le CV indique : « {_clip(hit.excerpt)} ». Quel était votre rôle, et quel résultat en est sorti ?",
                hit.label,
                "parcours",
                f"Extrait réel associé à {hit.label}.",
            )
        )
    for hit in hits:
        if hit.kind == "critere" or hit.status == "presente":
            continue
        if hit.status == "non_detectee":
            text = (
                f"Le poste mentionne « {hit.label} », qui est non détectée dans le CV. "
                "Si vous l'avez pratiquée, décrivez une réalisation réelle. Sinon, dites comment vous l'aborderiez."
            )
            justification = f"Compétence {hit.label} non détectée dans le CV."
        else:
            text = (
                f"« {hit.label} » n'est pas nommée clairement dans le CV. "
                "Quel contexte professionnel vous permet d'en parler ?"
            )
            justification = f"Compétence {hit.label} seulement équivalente."
        drafted.append(DraftQuestion(text, hit.label, "ecart", justification))
    if card.experience_excerpt:
        drafted.append(
            DraftQuestion(
                f"Concernant cet extrait du parcours : « {_clip(card.experience_excerpt)} ». Quel résultat concret en est sorti ?",
                "parcours",
                "parcours",
                "Extrait réel du parcours, sans expérience ajoutée.",
            )
        )
    if card.education_excerpt:
        drafted.append(
            DraftQuestion(
                f"Concernant cette formation : « {_clip(card.education_excerpt)} ». En quoi prépare-t-elle le poste ?",
                "formation",
                "parcours",
                "Extrait réel de la formation.",
            )
        )
    offer = _clip(description, 140)
    if offer:
        drafted.append(
            DraftQuestion(
                f"Le poste est décrit ainsi : « {offer} ». Quelle partie de votre parcours réel s'en rapproche le plus ?",
                "poste",
                "parcours",
                "Question reliée à l'offre, sans fait ajouté au CV.",
            )
        )
    for extra in _PREPARED:
        if len(drafted) >= TARGET_QUESTIONS:
            break
        drafted.append(extra)
    kept: list[DraftQuestion] = []
    seen: set[str] = set()
    for item in drafted:
        key = " ".join(item.text.casefold().split())
        if key in seen or contains_sensitive(item.text, full_name):
            continue
        seen.add(key)
        kept.append(item)
        if len(kept) >= MAX_QUESTIONS:
            break
    from app.nlp.llm import reformulate

    return reformulate(kept, full_name)


def _clip(text: str, limit: int = 160) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "..."


_PREPARED = (
    DraftQuestion(
        "Décrivez une réalisation professionnelle réelle et récente : votre rôle, le contexte et le résultat.",
        "parcours",
        "parcours",
        "Question de parcours. Aucun fait n'est ajouté au CV.",
    ),
    DraftQuestion(
        "Comment expliquez-vous un choix technique à une personne qui ne connaît pas le sujet ?",
        "parcours",
        "parcours",
        "Question de méthode, sans expérience inventée.",
    ),
    DraftQuestion(
        "Lorsqu'une compétence demandée vous est encore peu familière, comment vous organisez-vous pour la pratiquer ?",
        "parcours",
        "parcours",
        "Question de méthode, sans expérience inventée.",
    ),
)


def question_is_allowed(text: str, full_name: str) -> bool:
    cleaned = text.strip()
    if len(cleaned) < 10 or len(cleaned) > 400:
        return False
    return not contains_sensitive(cleaned, full_name)
