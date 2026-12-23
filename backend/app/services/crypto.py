"""Chiffrement des PDF au repos. Un ancien fichier en clair reste lisible."""

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from app.config import jwt_secret

MAGIC = b"SHENC1"


def _fernet() -> Fernet:
    digest = hashlib.sha256(jwt_secret().encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def seal(payload: bytes) -> bytes:
    return MAGIC + _fernet().encrypt(payload)


def open_bytes(payload: bytes) -> bytes:
    if not payload.startswith(MAGIC):
        return payload
    try:
        return _fernet().decrypt(payload[len(MAGIC) :])
    except InvalidToken:
        return payload
