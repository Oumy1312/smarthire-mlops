"""Publication des postes : une entreprise ne modifie que les siens."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import require_role
from app.jobs_rules import EXPERIENCE_LEVELS, JOB_STATUSES, JobDataError, clean_requirements, clean_text
from app.nlp.extract import skill_bucket
from app.models import JobPost, JobRequirement, User
from app.schemas import JobIn, JobOut, JobUpdate, RequirementOut

router = APIRouter(tags=["jobs"])


def to_job_out(job: JobPost) -> JobOut:
    return JobOut(
        id=job.id,
        title=job.title,
        description=job.description,
        experience_level=job.experience_level,  # type: ignore[arg-type]
        status=job.status,  # type: ignore[arg-type]
        company_name=job.company.name,
        requirements=[
            RequirementOut(id=item.id, label=item.label, kind=item.kind, skill_type=item.skill_type)  # type: ignore[arg-type]
            for item in job.requirements
        ],
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def prepare_job(payload: JobIn) -> tuple[str, str, str, list[tuple[str, str]]]:
    if payload.experience_level not in EXPERIENCE_LEVELS:
        raise JobDataError("Le niveau d'expérience n'est pas reconnu.")
    title = clean_text(payload.title, minimum=3, maximum=120, label="Le titre")
    description = clean_text(payload.description, minimum=20, maximum=4000, label="La description")
    requirements = clean_requirements([(item.label, item.kind) for item in payload.requirements])
    return title, description, payload.experience_level, requirements


def apply_requirements(job: JobPost, requirements: list[tuple[str, str]]) -> None:
    job.requirements.clear()
    for label, kind in requirements:
        job.requirements.append(JobRequirement(label=label, kind=kind, skill_type=skill_bucket(label)))


def owned_job(db: Session, user: User, job_id: int) -> JobPost:
    """Un poste inconnu et un poste d'une autre entreprise donnent la même réponse."""
    company = user.company
    if company is None:
        raise HTTPException(status_code=404, detail={"message": "Poste introuvable.", "criteria": []})
    job = db.scalar(
        select(JobPost)
        .where(JobPost.id == job_id, JobPost.company_id == company.id)
        .options(selectinload(JobPost.requirements), selectinload(JobPost.company))
    )
    if job is None:
        raise HTTPException(status_code=404, detail={"message": "Poste introuvable.", "criteria": []})
    return job


@router.get("/jobs", response_model=list[JobOut])
def list_open_jobs(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("candidat")),
) -> list[JobOut]:
    jobs = db.scalars(
        select(JobPost)
        .where(JobPost.status == "ouvert")
        .options(selectinload(JobPost.requirements), selectinload(JobPost.company))
        .order_by(JobPost.created_at.desc())
    ).all()
    return [to_job_out(job) for job in jobs]


@router.get("/me/jobs", response_model=list[JobOut])
def list_my_jobs(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("entreprise")),
) -> list[JobOut]:
    company = user.company
    if company is None:
        return []
    jobs = db.scalars(
        select(JobPost)
        .where(JobPost.company_id == company.id)
        .options(selectinload(JobPost.requirements), selectinload(JobPost.company))
        .order_by(JobPost.created_at.desc())
    ).all()
    return [to_job_out(job) for job in jobs]


@router.post("/jobs", response_model=JobOut, status_code=201)
def create_job(
    payload: JobIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("entreprise")),
) -> JobOut:
    company = user.company
    if company is None:
        raise HTTPException(status_code=403, detail={"message": "Aucune entreprise n'est liée à ce compte.", "criteria": []})
    try:
        title, description, level, requirements = prepare_job(payload)
    except JobDataError as error:
        raise HTTPException(status_code=422, detail={"message": str(error), "criteria": []}) from error
    job = JobPost(
        company_id=company.id,
        title=title,
        description=description,
        experience_level=level,
        status="ouvert",
    )
    apply_requirements(job, requirements)
    db.add(job)
    db.commit()
    db.refresh(job)
    job.company = company
    return to_job_out(job)


@router.put("/jobs/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    payload: JobUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("entreprise")),
) -> JobOut:
    if payload.status not in JOB_STATUSES:
        raise HTTPException(status_code=422, detail={"message": "Le statut du poste n'est pas reconnu.", "criteria": []})
    job = owned_job(db, user, job_id)
    try:
        title, description, level, requirements = prepare_job(payload)
    except JobDataError as error:
        raise HTTPException(status_code=422, detail={"message": str(error), "criteria": []}) from error
    job.title = title
    job.description = description
    job.experience_level = level
    job.status = payload.status
    apply_requirements(job, requirements)
    db.commit()
    db.refresh(job)
    return to_job_out(job)
