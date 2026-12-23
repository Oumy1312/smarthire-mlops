"""Réponses d'aide ancrées dans une fiche ou un test. Aucune décision de recrutement."""

import re
import unicodedata

from app.nlp.lexicon import fold
from app.nlp.score import DECISION_WARNING

MatchLine = tuple[str, str, str]


def company_reply(
    message: str,
    *,
    verdict: str,
    score: float,
    matches: list[MatchLine],
    questions: list[str],
) -> str:
    folded = fold(message)
    if _asks_salary(folded):
        return _close(
            "Cette fiche ne contient pas de salaire. Le score et le verdict éclairent seulement la lecture du CV. "
            "La rémunération reste un choix de l'entreprise."
        )
    if any(word in folded for word in ("recrute", "embauche", "retenir", "rejeter", "refuse")):
        return _close(
            f"Je ne prends pas de décision de recrutement. Le verdict enregistré est : {verdict}. "
            "Le choix reste à l'entreprise."
        )
    if any(word in folded for word in ("question", "entretien", "reformul")):
        if not questions:
            body = "Aucune question d'entretien n'est enregistrée sur cette fiche."
        else:
            lines = "\n".join(f"- {text}" for text in questions[:6])
            body = "Questions déjà préparées à partir du CV et des écarts :\n" + lines
        return _close(body)
    if any(word in folded for word in ("compétence", "competence", "detect", "détect", "manque")):
        return _close(_skills(matches) or "Aucune compétence n'est enregistrée sur cette fiche.")
    shown = f"{round(score * 100, 1)} / 100"
    gaps = _skills(matches)
    return _close(
        f"Le score indicatif est {shown}. Verdict : {verdict}.\n{gaps}\n"
        "Ce chiffre éclaire la lecture. Il ne tranche pas."
    )


def candidate_reply(
    message: str,
    *,
    verdict: str,
    undetected: list[str],
    recommendations: list[str],
    questions: list[str] | None = None,
    interview_granted: bool = False,
    findings: list[MatchLine] | None = None,
) -> str:
    folded = fold(message)
    if _asks_salary(folded):
        return (
            "Ce test ne contient aucune information de salaire. "
            "Il compare le CV au poste et donne un verdict, sans note chiffrée. "
            "La rémunération se discute avec l'entreprise, en dehors de cet outil."
        )
    missing = ", ".join(undetected) if undetected else "aucune compétence exigée n'est marquée non détectée"
    observed = _skills(findings or [])
    if any(word in folded for word in ("question", "entretien", "interroger", "poser", "demand")):
        if interview_granted and questions:
            lines = "\n".join(f"- {text}" for text in questions[:6])
            return (
                "L'entreprise vous a accordé un entretien. Exemples préparés à partir de votre CV :\n"
                f"{lines}\nAucun score ne vous est transmis."
            )
        return (
            "Ce test reste chez vous : l'entreprise ne le voit pas. "
            "Des exemples de questions apparaissent seulement si vous postulez et que l'entreprise accorde l'entretien. "
            f"D'après ce test, un échange porterait sur : {missing}. "
            "Il s'agirait de décrire une réalisation professionnelle réelle, seulement si vous en avez une. "
            "Aucun score n'est affiché."
        )
    if any(word in folded for word in ("score", "note", "classement", "point", "rang")):
        return (
            f"Aucun score chiffré n'est affiché. Le verdict de ce test est : {verdict}. "
            "Ce résultat reste chez vous et n'est pas envoyé à l'entreprise."
        )
    advice = " ".join(recommendations[:3])
    reading = observed or f"Compétences non détectées : {missing}."
    if any(word in folded for word in ("compétence", "competence", "detect", "détect", "manque", "modif", "conseil", "amélio", "signifie", "verdict")):
        return f"Verdict : {verdict}.\n{reading}\n{advice}".strip()
    return (
        f"Verdict : {verdict}.\n{reading}\n"
        "Je peux aussi indiquer sur quoi un entretien pourrait porter, sans afficher de score."
    )


def reply_keeps_facts(source: str, rewritten: str, *, allow_numbers: bool) -> bool:
    """Une reformulation ne peut pas ajouter un nombre, un critère sensible ou une décision."""
    if not rewritten or len(rewritten) < 10 or len(rewritten) > 1200:
        return False
    if re.search(r"\b(recrutez|embauchez|retenez|rejetez)\b", rewritten, re.IGNORECASE):
        return False
    source_numbers = set(re.findall(r"\d+(?:[.,]\d+)?", source))
    new_numbers = set(re.findall(r"\d+(?:[.,]\d+)?", rewritten))
    if not allow_numbers and new_numbers:
        return False
    if new_numbers - source_numbers:
        return False
    return True


def _asks_salary(folded: str) -> bool:
    plain = "".join(char for char in unicodedata.normalize("NFD", folded) if unicodedata.category(char) != "Mn")
    return re.search(r"\b(salaire|remuneration|pretention|paie|paye)\b", plain) is not None


def _skills(matches: list[MatchLine]) -> str:
    if not matches:
        return ""
    lines = []
    for label, status, excerpt in matches:
        line = f"- {label} : {status}"
        if excerpt:
            line += f" (« {excerpt[:160]} »)"
        lines.append(line)
    return "\n".join(lines)


def _close(body: str) -> str:
    return f"{body.strip()}\n\n{DECISION_WARNING}"
