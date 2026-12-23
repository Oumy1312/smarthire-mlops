"""Conseils de reformulation. Le mot « absente » n'est pas utilisé."""

from dataclasses import dataclass

from app.nlp.match import SkillHit
from app.nlp.score import ScoreCard


@dataclass
class Advice:
    text: str
    kind: str
    priority: int


def build_recommendations(hits: list[SkillHit], card: ScoreCard) -> list[Advice]:
    advice: list[Advice] = []
    for hit in hits:
        if hit.status == "equivalente" and hit.kind == "obligatoire":
            advice.append(
                Advice(
                    f"« {hit.label} » n'est pas nommée clairement. Écrivez-la explicitement si la réalisation du CV correspond.",
                    "competence",
                    1,
                )
            )
            continue
        if hit.status != "non_detectee":
            continue
        advice.append(
            Advice(
                f"La compétence « {hit.label} » est non détectée. "
                "Si vous l'avez pratiquée, ajoutez-la avec un exemple concret.",
                "competence",
                1 if hit.kind == "obligatoire" else 2,
            )
        )
    if card.subscores["experience"] == 0:
        advice.append(Advice("Précisez vos années d'expérience et le contexte de vos missions.", "experience", 2))
    if card.subscores["education"] == 0:
        advice.append(Advice("Indiquez vos diplômes ou certifications dans une section Formation.", "formation", 2))
    if not advice and card.verdict.endswith("modifier"):
        advice.append(Advice("Rendez plus explicites les compétences proches de celles demandées par le poste.", "clarte", 3))
    return advice
