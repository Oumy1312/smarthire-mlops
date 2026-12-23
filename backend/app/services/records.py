"""Enregistre un CV analysé et efface vraiment les données demandées."""

import json
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import data_dir
from app.services.crypto import seal
from app.models import Application, CompatibilityCheck, CvDocument, InterviewQuestion, JobPost, Recommendation, SkillMatch, User
from app.nlp.match import STATUS_LABELS, SkillHit
from app.nlp.pipeline import Analysis
from app.nlp.score import weights_from_subscores


def save_pdf(user_id: int, payload: bytes) -> Path:
    folder = data_dir() / "cv" / str(user_id)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{uuid4().hex}.pdf"
    path.write_bytes(seal(payload))
    return path


def store_document(db: Session, user: User, filename: str, path: Path, raw_text: str, analysis: Analysis) -> CvDocument:
    document = CvDocument(
        user_id=user.id,
        filename=filename[:180],
        stored_path=str(path),
        raw_text=raw_text,
        anonymized_text=analysis.anonymized_text,
        language=analysis.language,
        extracted_json=json.dumps(
            {"skills": analysis.skills, "dates": analysis.dates, "language": analysis.language},
            ensure_ascii=False,
        ),
    )
    db.add(document)
    db.flush()
    return document


def store_application(db: Session, job: JobPost, user: User, document: CvDocument, analysis: Analysis) -> Application:
    card = analysis.card
    application = Application(
        job_id=job.id,
        candidate_id=user.id,
        cv_id=document.id,
        consent=True,
        score=card.score,
        verdict=card.verdict,
        score_technical=card.subscores["technical"],
        score_experience=card.subscores["experience"],
        score_education=card.subscores["education"],
        score_soft=card.subscores["soft"],
        score_semantic=card.subscores["semantic"],
    )
    db.add(application)
    db.flush()
    _store_hits(db, analysis.hits, application_id=application.id)
    _store_criteria(db, analysis, application_id=application.id)
    for advice in analysis.recommendations:
        db.add(Recommendation(application_id=application.id, text=advice.text, kind=advice.kind, priority=advice.priority))
    for question in analysis.questions:
        db.add(
            InterviewQuestion(
                application_id=application.id,
                text=question.text,
                basis=question.basis[:80],
                category=question.category,
                justification=question.justification,
            )
        )
    db.flush()
    return application


def store_check(db: Session, job: JobPost, user: User, document: CvDocument, analysis: Analysis) -> CompatibilityCheck:
    check = CompatibilityCheck(
        job_id=job.id,
        candidate_id=user.id,
        cv_id=document.id,
        consent=True,
        verdict=analysis.card.verdict,
    )
    db.add(check)
    db.flush()
    _store_hits(db, analysis.hits, check_id=check.id)
    for advice in analysis.recommendations:
        db.add(Recommendation(check_id=check.id, text=advice.text, kind=advice.kind, priority=advice.priority))
    db.flush()
    return check


def subscores_of(application: Application) -> dict[str, float | None]:
    return {
        "technical": application.score_technical,
        "experience": application.score_experience,
        "education": application.score_education,
        "soft": application.score_soft,
        "semantic": application.score_semantic,
    }


def effective_of(application: Application, base: dict[str, float] | None = None) -> dict[str, float]:
    return weights_from_subscores(subscores_of(application), base)


def match_payload(match: SkillMatch) -> dict[str, str | float]:
    return {
        "label": match.label,
        "kind": match.kind,
        "bucket": match.bucket,
        "status": match.status,
        "status_label": STATUS_LABELS.get(match.status, match.status),
        "points": round(match.points, 4),
        "excerpt": match.excerpt,
    }


def remove_application(db: Session, application: Application) -> list[Path]:
    cv_id = application.cv_id
    db.delete(application)
    db.flush()
    return release_cv(db, cv_id)


def remove_check(db: Session, check: CompatibilityCheck) -> list[Path]:
    cv_id = check.cv_id
    db.delete(check)
    db.flush()
    return release_cv(db, cv_id)


def delete_account(db: Session, user: User) -> list[Path]:
    paths: list[Path] = []
    if user.role == "entreprise" and user.company is not None:
        jobs = db.scalars(select(JobPost).where(JobPost.company_id == user.company.id)).all()
        for job in jobs:
            for application in db.scalars(select(Application).where(Application.job_id == job.id)).all():
                paths.extend(remove_application(db, application))
            for check in db.scalars(select(CompatibilityCheck).where(CompatibilityCheck.job_id == job.id)).all():
                paths.extend(remove_check(db, check))
            db.delete(job)
        db.delete(user.company)
    else:
        for application in db.scalars(select(Application).where(Application.candidate_id == user.id)).all():
            paths.extend(remove_application(db, application))
        for check in db.scalars(select(CompatibilityCheck).where(CompatibilityCheck.candidate_id == user.id)).all():
            paths.extend(remove_check(db, check))
    for document in db.scalars(select(CvDocument).where(CvDocument.user_id == user.id)).all():
        paths.append(Path(document.stored_path))
        db.delete(document)
    db.delete(user)
    db.flush()
    return paths


def unlink_all(paths: list[Path]) -> None:
    for path in paths:
        if path.exists():
            path.unlink()


def release_cv(db: Session, cv_id: int) -> list[Path]:
    still_applied = db.scalar(select(Application.id).where(Application.cv_id == cv_id))
    still_checked = db.scalar(select(CompatibilityCheck.id).where(CompatibilityCheck.cv_id == cv_id))
    if still_applied or still_checked:
        return []
    document = db.get(CvDocument, cv_id)
    if document is None:
        return []
    path = Path(document.stored_path)
    db.delete(document)
    db.flush()
    return [path]


def _store_hits(db: Session, hits: list[SkillHit], *, application_id: int | None = None, check_id: int | None = None) -> None:
    for hit in hits:
        db.add(
            SkillMatch(
                application_id=application_id,
                check_id=check_id,
                label=hit.label[:80],
                kind=hit.kind,
                bucket=hit.bucket,
                status=hit.status,
                points=hit.points,
                similarity=hit.similarity,
                excerpt=hit.excerpt,
            )
        )


def _store_criteria(db: Session, analysis: Analysis, *, application_id: int) -> None:
    card = analysis.card
    rows = [
        ("Expérience", "experience", card.subscores["experience"], card.experience_excerpt),
        ("Formation et certifications", "education", card.subscores["education"], card.education_excerpt),
        ("Similarité CV / offre", "semantic", card.subscores["semantic"], card.semantic_excerpt),
    ]
    for label, bucket, points, excerpt in rows:
        if points is None:
            continue
        db.add(
            SkillMatch(
                application_id=application_id,
                label=label,
                kind="critere",
                bucket=bucket,
                status=_criterion_status(points),
                points=points,
                similarity=points,
                excerpt=excerpt,
            )
        )


def _criterion_status(points: float) -> str:
    if points >= 0.75:
        return "presente"
    if points > 0:
        return "equivalente"
    return "non_detectee"
