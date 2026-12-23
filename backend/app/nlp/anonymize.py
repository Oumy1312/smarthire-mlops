"""Retire du texte ce qui ne doit pas entrer dans le score ni dans les questions."""

import re

from app.nlp.lexicon import fold

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?:\+33|0)[1-9](?:[\s.]?\d{2}){4}")
# « 5 ans de » décrit une expérience. « 29 ans » isolé décrit un âge.
AGE = re.compile(r"\b\d{1,3}\s*ans\b(?!\s+(?:de|d'|d’|en|dans|comme|sur))", re.IGNORECASE)
AGE_LABEL = re.compile(r"\b(âge|age)\s*:?\s*\d{0,3}", re.IGNORECASE)
BIRTH = re.compile(r"\b(né|nee|née)\s+le\b[^.\n]*", re.IGNORECASE)
DATE = re.compile(r"\b\d{1,2}[/. -]\d{1,2}[/. -]\d{2,4}\b")
NATIONALITY = re.compile(r"nationalit[ée]\s*:?\s*[A-Za-zÀ-ÿ-]{2,}", re.IGNORECASE)
CIVILITY = re.compile(r"\b(monsieur|madame|mademoiselle|mme|mlle|m\.)\b", re.IGNORECASE)
GENDER = re.compile(r"\b(homme|femme|masculin|féminin|feminin|male|female)\b", re.IGNORECASE)
GENDER_LABEL = re.compile(r"\b(genre|sexe)\s*:\s*\S+", re.IGNORECASE)
PHOTO = re.compile(r"\bphoto(?:graphie)?\s*(?:d'identit[ée])?\s*:?\s*", re.IGNORECASE)
SENSITIVE = re.compile(
    r"(\b\d{1,3}\s*ans\b(?!\s+(?:de|d'|d’|en|dans|comme|sur))|\bâge\b|\bage\b|nationalit|"
    r"né le|nee le|née le|"
    r"\b(genre|sexe|photo|monsieur|madame|masculin|féminin|feminin|homme|femme|male|female)\b)",
    re.IGNORECASE,
)


def name_tokens(full_name: str) -> list[str]:
    return [part for part in re.split(r"\s+", full_name.strip()) if len(part) >= 3]


def anonymize(text: str, full_name: str) -> str:
    cleaned = text.replace("’", "'")
    for token in name_tokens(full_name):
        cleaned = re.sub(rf"(?i)(?<!\w){re.escape(token)}(?!\w)", " ", cleaned)
    cleaned = EMAIL.sub(" ", cleaned)
    cleaned = PHONE.sub(" ", cleaned)
    cleaned = BIRTH.sub(" ", cleaned)
    cleaned = NATIONALITY.sub(" ", cleaned)
    cleaned = AGE.sub(" ", cleaned)
    cleaned = AGE_LABEL.sub(" ", cleaned)
    cleaned = DATE.sub(" ", cleaned)
    cleaned = GENDER_LABEL.sub(" ", cleaned)
    cleaned = CIVILITY.sub(" ", cleaned)
    cleaned = GENDER.sub(" ", cleaned)
    cleaned = PHOTO.sub(" ", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r" *\n *", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def contains_sensitive(text: str, full_name: str = "") -> bool:
    if SENSITIVE.search(text):
        return True
    words = set(re.findall(r"[a-zàâéèêëïîôùûç]{3,}", fold(text)))
    return any(fold(token) in words for token in name_tokens(full_name))
