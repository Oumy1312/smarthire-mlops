"""Création des comptes et contrôle du rôle porté par le jeton."""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import decode_access_token

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail={"message": "Connexion requise.", "criteria": []})
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (PyJWTError, ValueError):
        raise HTTPException(status_code=401, detail={"message": "Session expirée ou invalide.", "criteria": []}) from None
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail={"message": "Session expirée ou invalide.", "criteria": []})
    return user


def require_role(role: str):
    """Ferme une route aux comptes qui n'ont pas le rôle attendu."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role != role:
            raise HTTPException(
                status_code=403,
                detail={"message": "Cette action est réservée à un autre espace.", "criteria": []},
            )
        return user

    return checker


def find_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))
