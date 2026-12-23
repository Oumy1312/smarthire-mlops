from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Role = Literal["candidat", "entreprise"]
ExperienceLevel = Literal["debutant", "intermediaire", "confirme", "senior"]
RequirementKind = Literal["obligatoire", "souhaitee"]
JobStatus = Literal["ouvert", "cloture"]


class RegisterIn(BaseModel):
    full_name: str
    email: str
    password: str
    role: Role
    company_name: str | None = None
    company_description: str | None = None


class LoginIn(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: Role
    company_name: str | None
    company_description: str | None = None
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class CriteriaOut(BaseModel):
    email: list[str]
    password: list[str]


class RequirementIn(BaseModel):
    label: str
    kind: RequirementKind


class RequirementOut(BaseModel):
    id: int
    label: str
    kind: RequirementKind
    skill_type: str = "technical"


class CompanyProfileIn(BaseModel):
    description: str


class WeightsIn(BaseModel):
    technical: float
    experience: float
    education: float
    soft: float
    semantic: float


class JobIn(BaseModel):
    title: str
    description: str
    experience_level: ExperienceLevel
    requirements: list[RequirementIn] = Field(default_factory=list)


class JobUpdate(JobIn):
    status: JobStatus


class JobOut(BaseModel):
    id: int
    title: str
    description: str
    experience_level: ExperienceLevel
    status: JobStatus
    company_name: str
    requirements: list[RequirementOut]
    created_at: datetime
    updated_at: datetime


class CandidateApplicationOut(BaseModel):
    id: int
    job_title: str
    company_name: str
    created_at: datetime
    transmitted: bool = True
    message: str


class FindingOut(BaseModel):
    label: str
    status_label: str
    excerpt: str = ""


class CheckOut(BaseModel):
    id: int
    job_id: int
    job_title: str
    company_name: str
    verdict: str
    undetected_skills: list[str]
    findings: list[FindingOut] = Field(default_factory=list)
    recommendations: list[str]
    created_at: datetime
    transmitted: bool = False
    message: str


class ApplicationSummary(BaseModel):
    id: int
    rank: int
    candidate_name: str
    candidate_email: str
    score: float
    verdict: str
    interview_granted: bool
    created_at: datetime


class CompanyListOut(BaseModel):
    warning: str
    weights: dict[str, float]
    threshold: float
    embedder: str
    applications: list[ApplicationSummary]


class MatchOut(BaseModel):
    label: str
    kind: str
    bucket: str
    status: str
    status_label: str
    points: float
    excerpt: str


class QuestionOut(BaseModel):
    id: int
    text: str
    basis: str
    category: str = "parcours"
    justification: str = ""


class QuestionIn(BaseModel):
    text: str


class ApplicationDetail(BaseModel):
    id: int
    candidate_name: str
    candidate_email: str
    score: float
    verdict: str
    created_at: datetime
    subscores: dict[str, float | None]
    effective_weights: dict[str, float]
    matches: list[MatchOut]
    criteria: list[MatchOut]
    questions: list[QuestionOut]
    recommendations: list[str]
    interview_granted: bool


class ApplicationDetailOut(BaseModel):
    warning: str
    weights: dict[str, float]
    threshold: float
    embedder: str
    application: ApplicationDetail


class HistoryApplication(BaseModel):
    id: int
    job_id: int
    job_title: str
    company_name: str
    created_at: datetime
    transmitted: bool = True
    interview_granted: bool = False
    questions: list[QuestionOut] = Field(default_factory=list)


class AssistantIn(BaseModel):
    message: str
    application_id: int | None = None
    check_id: int | None = None


class AssistantOut(BaseModel):
    reply: str


class InterviewGrantOut(BaseModel):
    interview_granted: bool
    message: str
    questions: list[QuestionOut] = Field(default_factory=list)


class HistoryCheck(BaseModel):
    id: int
    job_id: int
    job_title: str
    company_name: str
    verdict: str
    undetected_skills: list[str]
    findings: list[FindingOut] = Field(default_factory=list)
    recommendations: list[str]
    created_at: datetime
    transmitted: bool = False


class HistoryJob(BaseModel):
    id: int
    title: str
    status: str
    applications_count: int


class HistoryOut(BaseModel):
    role: Role
    applications: list[HistoryApplication] = Field(default_factory=list)
    checks: list[HistoryCheck] = Field(default_factory=list)
    jobs: list[HistoryJob] = Field(default_factory=list)
