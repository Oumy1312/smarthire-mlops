"""Règles de saisie des postes, séparées des routes pour rester testables."""

import re

EXPERIENCE_LEVELS = ("debutant", "intermediaire", "confirme", "senior")
REQUIREMENT_KINDS = ("obligatoire", "souhaitee")
JOB_STATUSES = ("ouvert", "cloture")


class JobDataError(ValueError):
    """Le poste ne respecte pas une règle de gestion."""


def clean_text(value: str, *, minimum: int, maximum: int, label: str) -> str:
    cleaned = " ".join(value.split())
    if len(cleaned) < minimum or len(cleaned) > maximum:
        raise JobDataError(f"{label} doit contenir entre {minimum} et {maximum} caractères.")
    return cleaned


def clean_requirements(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Normalise les compétences et refuse les doublons ou l'absence d'obligatoire."""
    cleaned: list[tuple[str, str]] = []
    seen: set[str] = set()
    for label, kind in items:
        if kind not in REQUIREMENT_KINDS:
            raise JobDataError("Chaque compétence est obligatoire ou souhaitée.")
        parts = [part.strip() for part in re.split(r"[,;/]", label) if part.strip()] or [label]
        for part in parts:
            name = clean_text(part, minimum=2, maximum=80, label="Une compétence")
            key = name.casefold()
            if key in seen:
                raise JobDataError(f"« {name} » est indiquée plusieurs fois.")
            seen.add(key)
            cleaned.append((name, kind))
    if len(cleaned) > 40:
        raise JobDataError("Un poste comporte au plus 40 compétences.")
    if not any(kind == "obligatoire" for _, kind in cleaned):
        raise JobDataError("Ajoutez au moins une compétence obligatoire.")
    return cleaned
