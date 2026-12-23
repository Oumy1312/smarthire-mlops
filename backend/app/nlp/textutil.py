"""Nettoyage, langue et découpage en sections."""

import re

from app.nlp.lexicon import fold

SECTION_KEYS = {
    "experience": {
        "expérience",
        "experience",
        "expérience professionnelle",
        "experience professionnelle",
        "parcours",
        "parcours professionnel",
        "professional experience",
    },
    "education": {
        "formation",
        "formations",
        "éducation",
        "education",
        "diplômes",
        "diplomes",
        "études",
        "etudes",
    },
    "skills": {
        "compétences",
        "competences",
        "compétences techniques",
        "skills",
        "technical skills",
    },
    "certs": {
        "certifications",
        "certification",
        "certificats",
        "certificates",
    },
}


def clean_extracted(text: str) -> str:
    text = text.replace("\x00", " ").replace("’", "'")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def detect_language(text: str) -> str:
    """fr par défaut. L'anglais est reconnu pour l'analyse des CV."""
    sample = text.strip()
    if len(sample) < 20:
        return "fr"
    try:
        from langdetect import detect

        code = detect(sample)
    except Exception:
        return "fr"
    if code.startswith("en"):
        return "en"
    return "fr"


def split_sections(text: str) -> dict[str, str]:
    sections = {"intro": [], "experience": [], "education": [], "skills": [], "certs": []}
    current = "intro"
    for line in text.splitlines():
        key = _heading(line)
        if key:
            current = key
            continue
        sections[current].append(line)
    return {name: clean_extracted("\n".join(lines)) for name, lines in sections.items()}


def extract_dates(text: str) -> list[str]:
    """Années et dates chiffrées. L'ordre d'apparition est conservé, sans doublon."""
    found = re.findall(r"\b(?:19|20)\d{2}\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", text)
    unique: list[str] = []
    for item in found:
        if item not in unique:
            unique.append(item)
    return unique


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[\.\!\?])\s+|\n+", text)
    return [part.strip() for part in parts if len(part.strip()) >= 3]


def _heading(line: str) -> str | None:
    folded = fold(re.sub(r"[:\-–]+$", "", line.strip()))
    if not folded or len(folded) > 40:
        return None
    for key, names in SECTION_KEYS.items():
        if folded in names:
            return key
    return None
