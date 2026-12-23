"""Critères d'e-mail et de mot de passe, partagés par l'inscription et les tests."""

from dataclasses import dataclass

from email_validator import EmailNotValidError, validate_email

EMAIL_FORMAT = "Une adresse du type nom@domaine.fr"
EMAIL_LENGTH = "254 caractères au maximum"
PASSWORD_MIN = "Au moins 8 caractères"
PASSWORD_MAX = "72 caractères au maximum"
PASSWORD_LOWER = "Au moins une lettre minuscule"
PASSWORD_UPPER = "Au moins une lettre majuscule"
PASSWORD_DIGIT = "Au moins un chiffre"
PASSWORD_SPECIAL = "Au moins un caractère spécial (ni lettre, ni chiffre, ni espace)"

EMAIL_CRITERIA = [EMAIL_FORMAT, EMAIL_LENGTH]
PASSWORD_CRITERIA = [
    PASSWORD_MIN,
    PASSWORD_MAX,
    PASSWORD_LOWER,
    PASSWORD_UPPER,
    PASSWORD_DIGIT,
    PASSWORD_SPECIAL,
]


@dataclass(frozen=True)
class CredentialError(Exception):
    """Un ou plusieurs critères ne sont pas remplis."""

    criteria: list[str]

    def __str__(self) -> str:
        return " ".join(self.criteria)


def normalize_email(value: str) -> str:
    """Retourne l'adresse en minuscules, ou lève les critères qui échouent."""
    raw = value.strip()
    failed: list[str] = []
    if len(raw) == 0 or len(raw) > 254:
        failed.append(EMAIL_LENGTH)
    try:
        checked = validate_email(raw, check_deliverability=False)
    except EmailNotValidError:
        failed.append(EMAIL_FORMAT)
        raise CredentialError(_unique(failed)) from None
    if failed:
        raise CredentialError(failed)
    # La comparaison des comptes ignore la casse.
    return checked.normalized.lower()


def password_failures(password: str) -> list[str]:
    """Liste les critères de mot de passe non remplis. Une liste vide signifie que le mot de passe est accepté."""
    failed: list[str] = []
    if len(password) < 8:
        failed.append(PASSWORD_MIN)
    if len(password) > 72 or len(password.encode("utf-8")) > 72:
        failed.append(PASSWORD_MAX)
    if not any(character.islower() for character in password):
        failed.append(PASSWORD_LOWER)
    if not any(character.isupper() for character in password):
        failed.append(PASSWORD_UPPER)
    if not any(character.isdigit() for character in password):
        failed.append(PASSWORD_DIGIT)
    if not any(_is_special(character) for character in password):
        failed.append(PASSWORD_SPECIAL)
    return failed


def assert_password(password: str) -> None:
    failed = password_failures(password)
    if failed:
        raise CredentialError(failed)


def _is_special(character: str) -> bool:
    return not character.isalnum() and not character.isspace()


def _unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))
