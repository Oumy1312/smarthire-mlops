"""Hachage des mots de passe et jetons d'accès."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.config import jwt_hours, jwt_secret

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(user_id: int, role: str) -> str:
    expires = datetime.now(UTC) + timedelta(hours=jwt_hours())
    payload = {"sub": str(user_id), "role": role, "exp": expires}
    return jwt.encode(payload, jwt_secret(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict[str, str]:
    """Lève jwt.PyJWTError si le jeton est absent, modifié ou expiré."""
    payload = jwt.decode(token, jwt_secret(), algorithms=[ALGORITHM])
    return {"sub": str(payload["sub"]), "role": str(payload["role"])}
