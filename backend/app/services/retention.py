"""Efface les CV, candidatures et tests plus vieux que la durée de conservation."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import retention_days
from app.models import Application, CompatibilityCheck
from app.services.records import remove_application, remove_check, unlink_all


def _aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def purge_expired(db: Session, days: int | None = None) -> list[Path]:
    limit = retention_days() if days is None else days
    cutoff = datetime.now(UTC) - timedelta(days=limit)
    paths: list[Path] = []
    applications = db.scalars(select(Application)).all()
    for application in applications:
        if _aware(application.created_at) < cutoff:
            paths.extend(remove_application(db, application))
    checks = db.scalars(select(CompatibilityCheck)).all()
    for check in checks:
        if _aware(check.created_at) < cutoff:
            paths.extend(remove_check(db, check))
    return paths


def purge_and_unlink(db: Session) -> None:
    paths = purge_expired(db)
    db.commit()
    unlink_all(paths)
