"""Repère les compétences par règles et par PhraseMatcher, puis les ramène au dictionnaire."""

import re

from rapidfuzz import fuzz, process

from app.nlp.lexicon import ALIASES, CANONICAL, display_name, fold, resolve_key

_PHRASES = sorted(set(CANONICAL) | set(ALIASES), key=len, reverse=True)
_MATCHER = None
_NLP = None


def _phrase_matcher():
    """spaCy PhraseMatcher si le paquet est installé. Les règles suffisent sinon."""
    global _MATCHER, _NLP
    if _MATCHER is not None or _NLP is False:
        return _MATCHER
    try:
        import spacy
        from spacy.matcher import PhraseMatcher
    except ImportError:
        _NLP = False
        return None
    _NLP = spacy.blank("fr")
    _MATCHER = PhraseMatcher(_NLP.vocab, attr="LOWER")
    _MATCHER.add("SKILL", [_NLP.make_doc(phrase) for phrase in _PHRASES])
    return _MATCHER

_CANON_KEYS = list(CANONICAL)


def extract_skills(text: str) -> list[str]:
    """Liste canonique, sans doublon. L'ordre n'a pas d'effet sur le score."""
    found: set[str] = set()
    found.update(_by_rules(text))
    found.update(_by_phrases(text))
    found.update(_by_fuzzy_tokens(text))
    return sorted(found)


def skill_bucket(label: str) -> str:
    key = resolve_key(label)
    if key is None:
        key = fold(label)
    from app.nlp.lexicon import SOFT_KEYS

    return "soft" if key in SOFT_KEYS else "technical"


def _by_rules(text: str) -> set[str]:
    folded = fold(text)
    found: set[str] = set()
    for phrase in _PHRASES:
        if re.search(rf"(?<![\w.]){re.escape(phrase)}(?!\w)", folded):
            key = resolve_key(phrase)
            if key:
                found.add(display_name(key))
    return found


def _by_phrases(text: str) -> set[str]:
    matcher = _phrase_matcher()
    if matcher is None or _NLP is None or _NLP is False:
        return set()
    doc = _NLP(text.replace("’", "'"))
    found: set[str] = set()
    for _match_id, start, end in matcher(doc):
        key = resolve_key(doc[start:end].text)
        if key:
            found.add(display_name(key))
    return found


def _by_fuzzy_tokens(text: str) -> set[str]:
    """rapidfuzz rapproche une graphie proche (Postgressql) du nom canonique."""
    found: set[str] = set()
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9.+#-]{3,}", text)
    for token in tokens:
        folded = fold(token)
        if resolve_key(folded):
            continue
        match = process.extractOne(folded, _CANON_KEYS, scorer=fuzz.WRatio, score_cutoff=94)
        if match:
            found.add(display_name(match[0]))
    return found
