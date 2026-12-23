"""Assistant ancré dans une fiche entreprise ou un test candidat."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user
from app.models import Application, CompatibilityCheck, User
from app.nlp.assistant import candidate_reply, company_reply
from app.nlp.llm import polish_reply
from app.nlp.match import STATUS_LABELS
from app.routers.applications import _owned_application, fail
from app.schemas import AssistantIn, AssistantOut

router = APIRouter(tags=["assistant"])


@router.post("/assistant", response_model=AssistantOut)
def ask(
    payload: AssistantIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssistantOut:
    message = payload.message.strip()
    if len(message) < 2 or len(message) > 400:
        fail(422, "Écrivez une question de 2 à 400 caractères.")
    if user.role == "entreprise":
        if payload.application_id is None:
            fail(422, "Ouvrez la fiche d'une candidature pour interroger l'assistant.")
        application = _owned_application(db, user, payload.application_id)
        matches = [
            (item.label, STATUS_LABELS.get(item.status, item.status), item.excerpt)
            for item in application.matches
            if item.kind != "critere"
        ]
        reply = company_reply(
            message,
            verdict=application.verdict,
            score=application.score,
            matches=matches,
            questions=[item.text for item in application.questions],
        )
        return AssistantOut(reply=polish_reply(reply, allow_numbers=True))
    if user.role != "candidat" or payload.check_id is None:
        fail(422, "Ouvrez un test de compatibilité pour interroger l'assistant.")
    check = db.scalar(
        select(CompatibilityCheck)
        .where(CompatibilityCheck.id == payload.check_id, CompatibilityCheck.candidate_id == user.id)
        .options(selectinload(CompatibilityCheck.matches), selectinload(CompatibilityCheck.recommendations))
    )
    if check is None:
        fail(404, "Ce test est introuvable.")
    undetected = [item.label for item in check.matches if item.kind != "critere" and item.status == "non_detectee"]
    findings = [
        (item.label, STATUS_LABELS.get(item.status, item.status), item.excerpt)
        for item in check.matches
        if item.kind != "critere"
    ]
    application = db.scalar(
        select(Application)
        .where(Application.job_id == check.job_id, Application.candidate_id == user.id)
        .options(selectinload(Application.questions))
    )
    granted = bool(application and application.interview_granted)
    reply = candidate_reply(
        message,
        verdict=check.verdict,
        undetected=undetected,
        recommendations=[item.text for item in check.recommendations],
        questions=[item.text for item in application.questions] if granted and application is not None else [],
        interview_granted=granted,
        findings=findings,
    )
    return AssistantOut(reply=polish_reply(reply, allow_numbers=False))
