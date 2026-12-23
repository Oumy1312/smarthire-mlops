"""Inscription, connexion et lecture du profil."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.credentials import (
    EMAIL_CRITERIA,
    PASSWORD_CRITERIA,
    CredentialError,
    assert_password,
    normalize_email,
)
from app.database import get_db
from app.deps import find_user_by_email, get_current_user
from app.jobs_rules import JobDataError, clean_text
from app.models import Company, User
from app.nlp.score import WEIGHTS, configured_weights
from app.schemas import CompanyProfileIn, CriteriaOut, LoginIn, RegisterIn, TokenOut, UserOut, WeightsIn
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def user_out(user: User) -> UserOut:
    company = user.company
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,  # type: ignore[arg-type]
        company_name=company.name if company is not None else None,
        company_description=company.description if company is not None else None,
        created_at=user.created_at,
    )


def issue_token(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user.id, user.role), user=user_out(user))


@router.get("/criteria", response_model=CriteriaOut)
def criteria() -> CriteriaOut:
    return CriteriaOut(email=EMAIL_CRITERIA, password=PASSWORD_CRITERIA)


@router.post("/register", response_model=TokenOut, status_code=201)
def register(payload: RegisterIn, db: Session = Depends(get_db)) -> TokenOut:
    try:
        email = normalize_email(payload.email)
        assert_password(payload.password)
        full_name = clean_text(payload.full_name, minimum=2, maximum=80, label="Le nom")
        company_name = None
        company_description = ""
        if payload.role == "entreprise":
            if not payload.company_name:
                raise JobDataError("Le nom de l'entreprise est obligatoire.")
            company_name = clean_text(payload.company_name, minimum=2, maximum=120, label="Le nom de l'entreprise")
            if payload.company_description and payload.company_description.strip():
                company_description = clean_text(
                    payload.company_description,
                    minimum=2,
                    maximum=1000,
                    label="La description de l'entreprise",
                )
    except CredentialError as error:
        raise HTTPException(
            status_code=422,
            detail={"message": "L'e-mail ou le mot de passe ne respecte pas les critères.", "criteria": error.criteria},
        ) from error
    except JobDataError as error:
        raise HTTPException(status_code=422, detail={"message": str(error), "criteria": []}) from error

    if find_user_by_email(db, email) is not None:
        raise HTTPException(status_code=409, detail={"message": "Cette adresse e-mail est déjà utilisée.", "criteria": []})

    user = User(email=email, password_hash=hash_password(payload.password), full_name=full_name, role=payload.role)
    db.add(user)
    try:
        db.flush()
        if company_name is not None:
            db.add(Company(owner_id=user.id, name=company_name, description=company_description))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail={"message": "Cette adresse e-mail est déjà utilisée.", "criteria": []}) from None
    db.refresh(user)
    return issue_token(user)


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    try:
        email = normalize_email(payload.email)
    except CredentialError as error:
        raise HTTPException(
            status_code=422,
            detail={"message": "L'adresse e-mail ne respecte pas les critères.", "criteria": error.criteria},
        ) from error
    user = find_user_by_email(db, email)
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail={"message": "E-mail ou mot de passe incorrect.", "criteria": []})
    return issue_token(user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return user_out(user)


@router.put("/me/company", response_model=UserOut)
def update_company(
    payload: CompanyProfileIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    if user.company is None:
        raise HTTPException(status_code=404, detail={"message": "Aucune entreprise n'est liée à ce compte.", "criteria": []})
    try:
        description = ""
        if payload.description.strip():
            description = clean_text(payload.description, minimum=2, maximum=1000, label="La description de l'entreprise")
    except JobDataError as error:
        raise HTTPException(status_code=422, detail={"message": str(error), "criteria": []}) from error
    user.company.description = description
    db.commit()
    return user_out(user)


@router.get("/me/weights", response_model=WeightsIn)
def read_weights(user: User = Depends(get_current_user)) -> WeightsIn:
    if user.company is None:
        raise HTTPException(status_code=404, detail={"message": "Aucune entreprise n'est liée à ce compte.", "criteria": []})
    company = user.company
    values = configured_weights(
        {
            "technical": company.weight_technical,
            "experience": company.weight_experience,
            "education": company.weight_education,
            "soft": company.weight_soft,
            "semantic": company.weight_semantic,
        }
    )
    return WeightsIn(**values)


@router.put("/me/weights", response_model=WeightsIn)
def update_weights(
    payload: WeightsIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeightsIn:
    if user.company is None:
        raise HTTPException(status_code=404, detail={"message": "Aucune entreprise n'est liée à ce compte.", "criteria": []})
    values = {name: getattr(payload, name) for name in WEIGHTS}
    if any(value < 0 or value > 1 for value in values.values()):
        raise HTTPException(status_code=422, detail={"message": "Chaque poids est compris entre 0 et 1.", "criteria": []})
    if abs(sum(values.values()) - 1) > 0.02:
        raise HTTPException(status_code=422, detail={"message": "Les cinq poids doivent totaliser 100 %.", "criteria": []})
    user.company.weight_technical = values["technical"]
    user.company.weight_experience = values["experience"]
    user.company.weight_education = values["education"]
    user.company.weight_soft = values["soft"]
    user.company.weight_semantic = values["semantic"]
    db.commit()
    return payload
