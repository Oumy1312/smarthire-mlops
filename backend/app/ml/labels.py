"""Libellés du verdict à partir des cinq sous-scores.

La règle est celle de ``build_score`` : la note doit être strictement
supérieure à 0,60 et aucune compétence obligatoire ne doit manquer.
"""

from app.nlp.score import SCORE_THRESHOLD, WEIGHTS

FEATURES = (
    "technical",
    "experience",
    "education",
    "soft",
    "semantic",
    "missing_required",
)


def combined_score(
    technical: float,
    experience: float,
    education: float,
    soft: float,
    semantic: float,
) -> float:
    return (
        WEIGHTS["technical"] * technical
        + WEIGHTS["experience"] * experience
        + WEIGHTS["education"] * education
        + WEIGHTS["soft"] * soft
        + WEIGHTS["semantic"] * semantic
    )


def rule_label(
    technical: float,
    experience: float,
    education: float,
    soft: float,
    semantic: float,
    missing_required: int,
) -> int:
    """1 si le verdict des règles est « CV adapté », 0 s'il est « CV à modifier »."""
    score = combined_score(technical, experience, education, soft, semantic)
    if score > SCORE_THRESHOLD and missing_required == 0:
        return 1
    return 0
