"""Petit jeu annoté pour la précision, le rappel et le F1 de l'extraction."""

from app.nlp.extract import extract_skills

GOLD: list[tuple[str, set[str]]] = [
    (
        "Développeur Python et React, bases SQL. Travail d'équipe.",
        {"Python", "React", "SQL", "Travail d'équipe"},
    ),
    (
        "JS, Node.js et PostgreSQL au quotidien.",
        {"JavaScript", "Node.js", "PostgreSQL"},
    ),
    (
        "Expérience Kubernetes (k8s) et Docker.",
        {"Kubernetes", "Docker"},
    ),
    (
        "Django et Python, Git, Docker.",
        {"Django", "Python", "Git", "Docker"},
    ),
    (
        "Communication et leadership au quotidien.",
        {"Communication", "Leadership"},
    ),
    (
        "TypeScript, React.js et MySQL.",
        {"TypeScript", "React", "MySQL"},
    ),
    (
        "Pandas, NumPy et machine learning.",
        {"Pandas", "NumPy", "Machine learning"},
    ),
    (
        "Figma, Agile et Scrum.",
        {"Figma", "Agile", "Scrum"},
    ),
    (
        "Azure, AWS et Linux.",
        {"Azure", "AWS", "Linux"},
    ),
    (
        "Angular, HTML et CSS.",
        {"Angular", "HTML", "CSS"},
    ),
    (
        "FastAPI et PostgreSQL en production.",
        {"FastAPI", "PostgreSQL"},
    ),
]

# Douze CV annotés à la main pour un poste React obligatoire, PostgreSQL souhaitée, niveau confirmé.
# Le score humain suit l'adéquation visible : React, PostgreSQL ou SQL, années, diplôme.
RANKING_DESCRIPTION = "Concevoir des interfaces React et des API pour une équipe produit."
RANKING_REQUIREMENTS = [("React", "obligatoire"), ("PostgreSQL", "souhaitee")]
RANKING_GOLD: list[tuple[str, float]] = [
    (
        "Compétences\nReact, PostgreSQL, TypeScript.\nExpérience\n8 ans de développement d'interfaces.\nFormation\nDoctorat informatique.",
        0.96,
    ),
    (
        "Compétences\nReact et PostgreSQL.\nExpérience\n6 ans de développement.\nFormation\nMaster informatique.",
        0.90,
    ),
    (
        "Compétences\nReact et SQL.\nExpérience\n5 ans de développement.\nFormation\nMaster informatique.",
        0.84,
    ),
    (
        "Compétences\nReact.\nExpérience\n5 ans de développement.\nFormation\nLicence informatique.",
        0.78,
    ),
    (
        "Compétences\nReact.js.\nExpérience\n4 ans de développement.\nFormation\nBachelor informatique.",
        0.72,
    ),
    (
        "Compétences\nReact.\nExpérience\n1 an de développement.\nFormation\nMaster informatique.",
        0.62,
    ),
    (
        "Compétences\nJavaScript et PostgreSQL.\nExpérience\n6 ans de développement.\nFormation\nMaster informatique.",
        0.48,
    ),
    (
        "Compétences\nPython et Django.\nExpérience\n8 ans de développement.\nFormation\nMaster informatique.",
        0.40,
    ),
    (
        "Compétences\nVue.\nExpérience\n5 ans de développement.\nFormation\nMaster informatique.",
        0.36,
    ),
    (
        "Compétences\nDocker et Kubernetes.\nExpérience\n2 ans d'exploitation.\nFormation\nLicence.",
        0.28,
    ),
    (
        "Compétences\nCommunication et leadership.\nExpérience\n10 ans d'encadrement.\nFormation\nMaster.",
        0.18,
    ),
    (
        "Expérience\n3 ans d'accueil du public.\nFormation\nBac.",
        0.12,
    ),
]


def precision_recall_f1(predicted: set[str], expected: set[str]) -> tuple[float, float, float]:
    if not predicted and not expected:
        return 1.0, 1.0, 1.0
    true_positive = len(predicted & expected)
    precision = true_positive / len(predicted) if predicted else 0.0
    recall = true_positive / len(expected) if expected else 0.0
    if precision + recall == 0:
        return precision, recall, 0.0
    f1 = 2 * precision * recall / (precision + recall)
    return precision, recall, f1


def gold_scores() -> list[tuple[float, float, float]]:
    scores = []
    for text, expected in GOLD:
        scores.append(precision_recall_f1(set(extract_skills(text)), expected))
    return scores


def pearson(left: list[float], right: list[float]) -> float:
    count = len(left)
    if count == 0 or count != len(right):
        return 0.0
    mean_left = sum(left) / count
    mean_right = sum(right) / count
    numerator = sum((item - mean_left) * (other - mean_right) for item, other in zip(left, right))
    left_scale = sum((item - mean_left) ** 2 for item in left) ** 0.5
    right_scale = sum((item - mean_right) ** 2 for item in right) ** 0.5
    if left_scale == 0 or right_scale == 0:
        return 0.0
    return numerator / (left_scale * right_scale)


def ranking_study() -> tuple[float, int]:
    """Corrélation avec le jugement annoté, et CV communs dans les deux top 10."""
    from app.nlp.embed import HashEmbedder
    from app.nlp.pipeline import analyze

    scored: list[tuple[int, float, float]] = []
    for index, (text, human) in enumerate(RANKING_GOLD):
        card = analyze(
            text,
            requirements=RANKING_REQUIREMENTS,
            experience_level="confirme",
            description=RANKING_DESCRIPTION,
            full_name="Candidat Test",
            embedder=HashEmbedder(),
        ).card
        scored.append((index, card.score, human))
    correlation = pearson([item[1] for item in scored], [item[2] for item in scored])
    by_system = [item[0] for item in sorted(scored, key=lambda item: -item[1])[:10]]
    by_human = [item[0] for item in sorted(scored, key=lambda item: -item[2])[:10]]
    return correlation, len(set(by_system) & set(by_human))
