import pytest

from app.credentials import (
    EMAIL_FORMAT,
    EMAIL_LENGTH,
    PASSWORD_DIGIT,
    PASSWORD_LOWER,
    PASSWORD_MAX,
    PASSWORD_MIN,
    PASSWORD_SPECIAL,
    PASSWORD_UPPER,
    CredentialError,
    normalize_email,
    password_failures,
)

VALID_PASSWORD = "Analyse1!"


def test_email_valide_est_normalise():
    assert normalize_email("  Ada.Lovelace@Example.COM ") == "ada.lovelace@example.com"


def test_email_invalide_annonce_le_format():
    with pytest.raises(CredentialError) as error:
        normalize_email("ada.example.com")
    assert EMAIL_FORMAT in error.value.criteria


def test_email_trop_long():
    with pytest.raises(CredentialError) as error:
        normalize_email("a" * 250 + "@b.co")
    assert EMAIL_LENGTH in error.value.criteria


def test_mot_de_passe_trop_simple_liste_tous_les_criteres_manquants():
    failed = password_failures("court")
    assert PASSWORD_MIN in failed
    assert PASSWORD_UPPER in failed
    assert PASSWORD_DIGIT in failed
    assert PASSWORD_SPECIAL in failed
    assert PASSWORD_LOWER not in failed


def test_mot_de_passe_accepte():
    assert password_failures(VALID_PASSWORD) == []


def test_mot_de_passe_trop_long():
    failed = password_failures("A1!" + ("b" * 70))
    assert PASSWORD_MAX in failed
