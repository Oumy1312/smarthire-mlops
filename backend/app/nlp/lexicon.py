"""Dictionnaire local, sous-ensemble de libellés proches d'ESCO, et alias.

JS et JavaScript désignent la même compétence. RELATED relie une exigence
à une compétence voisine déjà présente dans le CV (PostgreSQL et SQL).
"""

# Clé normalisée → libellé affiché.
CANONICAL: dict[str, str] = {
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "java": "Java",
    "c++": "C++",
    "c#": "C#",
    "php": "PHP",
    "sql": "SQL",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "react": "React",
    "next.js": "Next.js",
    "angular": "Angular",
    "vue": "Vue",
    "node.js": "Node.js",
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "spring": "Spring",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "git": "Git",
    "html": "HTML",
    "css": "CSS",
    "linux": "Linux",
    "aws": "AWS",
    "azure": "Azure",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "machine learning": "Machine learning",
    "nlp": "NLP",
    "excel": "Excel",
    "figma": "Figma",
    "agile": "Agile",
    "scrum": "Scrum",
    "communication": "Communication",
    "travail d'équipe": "Travail d'équipe",
    "leadership": "Leadership",
    "autonomie": "Autonomie",
    "rigueur": "Rigueur",
    "adaptabilité": "Adaptabilité",
    "gestion du temps": "Gestion du temps",
    "négociation": "Négociation",
    "pédagogie": "Pédagogie",
}

ALIASES: dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "postgres": "postgresql",
    "postgre": "postgresql",
    "k8s": "kubernetes",
    "react.js": "react",
    "reactjs": "react",
    "nextjs": "next.js",
    "node": "node.js",
    "nodejs": "node.js",
    "ml": "machine learning",
    "teamwork": "travail d'équipe",
    "travail d equipe": "travail d'équipe",
    "team work": "travail d'équipe",
    "esprit d'équipe": "travail d'équipe",
}

# Exigence → compétences du CV qui la couvrent de façon voisine.
RELATED: dict[str, set[str]] = {
    "postgresql": {"sql"},
    "mysql": {"sql"},
    "react": {"javascript", "next.js"},
    "django": {"python"},
    "flask": {"python"},
    "fastapi": {"python"},
    "kubernetes": {"docker"},
}

SOFT_KEYS = {
    "communication",
    "travail d'équipe",
    "leadership",
    "autonomie",
    "rigueur",
    "adaptabilité",
    "gestion du temps",
    "négociation",
    "pédagogie",
}


def fold(value: str) -> str:
    return " ".join(value.replace("’", "'").replace("`", "'").casefold().split())


def display_name(key: str) -> str:
    return CANONICAL.get(key, key)


def resolve_key(raw: str) -> str | None:
    """Retourne la clé canonique si le libellé est connu, sans approximation floue."""
    folded = fold(raw)
    if folded in ALIASES:
        return ALIASES[folded]
    if folded in CANONICAL:
        return folded
    return None
