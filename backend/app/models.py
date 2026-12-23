"""Comptes, postes, CV, candidatures et tests de compatibilité."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def now_utc() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    company: Mapped["Company | None"] = relationship(back_populates="owner", uselist=False)
    cvs: Mapped[list["CvDocument"]] = relationship(back_populates="owner")
    applications: Mapped[list["Application"]] = relationship(back_populates="candidate")
    checks: Mapped[list["CompatibilityCheck"]] = relationship(back_populates="candidate")


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    weight_technical: Mapped[float | None] = mapped_column(Float, nullable=True)
    weight_experience: Mapped[float | None] = mapped_column(Float, nullable=True)
    weight_education: Mapped[float | None] = mapped_column(Float, nullable=True)
    weight_soft: Mapped[float | None] = mapped_column(Float, nullable=True)
    weight_semantic: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    owner: Mapped[User] = relationship(back_populates="company")
    jobs: Mapped[list["JobPost"]] = relationship(back_populates="company")


class JobPost(Base):
    __tablename__ = "job_posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    experience_level: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), default="ouvert", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)

    company: Mapped[Company] = relationship(back_populates="jobs")
    requirements: Mapped[list["JobRequirement"]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobRequirement.id",
    )
    applications: Mapped[list["Application"]] = relationship(back_populates="job")
    checks: Mapped[list["CompatibilityCheck"]] = relationship(back_populates="job")


class JobRequirement(Base):
    __tablename__ = "job_requirements"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("job_posts.id"), index=True)
    label: Mapped[str] = mapped_column(String(80))
    kind: Mapped[str] = mapped_column(String(20))
    skill_type: Mapped[str] = mapped_column(String(20), default="technical")

    job: Mapped[JobPost] = relationship(back_populates="requirements")


class CvDocument(Base):
    """PDF déposé par un candidat. L'entreprise du poste peut ouvrir celui d'une candidature."""

    __tablename__ = "cv_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    filename: Mapped[str] = mapped_column(String(180))
    stored_path: Mapped[str] = mapped_column(String(400))
    raw_text: Mapped[str] = mapped_column(Text)
    anonymized_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(8))
    extracted_json: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    owner: Mapped[User] = relationship(back_populates="cvs")


class Application(Base):
    """Une candidature transmise. Le score n'est lisible que par l'entreprise du poste."""

    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("job_id", "candidate_id", name="uq_application_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("job_posts.id"), index=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    cv_id: Mapped[int] = mapped_column(ForeignKey("cv_documents.id"))
    consent: Mapped[bool] = mapped_column(Boolean, default=False)
    score: Mapped[float] = mapped_column(Float)
    verdict: Mapped[str] = mapped_column(String(80))
    score_technical: Mapped[float | None] = mapped_column(Float, nullable=True)
    score_experience: Mapped[float | None] = mapped_column(Float, nullable=True)
    score_education: Mapped[float | None] = mapped_column(Float, nullable=True)
    score_soft: Mapped[float | None] = mapped_column(Float, nullable=True)
    score_semantic: Mapped[float | None] = mapped_column(Float, nullable=True)
    interview_granted: Mapped[bool] = mapped_column(Boolean, default=False)
    interview_granted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    job: Mapped[JobPost] = relationship(back_populates="applications")
    candidate: Mapped[User] = relationship(back_populates="applications")
    cv: Mapped[CvDocument] = relationship()
    matches: Mapped[list["SkillMatch"]] = relationship(back_populates="application", cascade="all, delete-orphan")
    questions: Mapped[list["InterviewQuestion"]] = relationship(back_populates="application", cascade="all, delete-orphan")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="application", cascade="all, delete-orphan")


class CompatibilityCheck(Base):
    """Test privé. Aucun score n'est stocké : rien ne peut être renvoyé à l'entreprise."""

    __tablename__ = "compatibility_checks"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("job_posts.id"), index=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    cv_id: Mapped[int] = mapped_column(ForeignKey("cv_documents.id"))
    consent: Mapped[bool] = mapped_column(Boolean, default=False)
    verdict: Mapped[str] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    job: Mapped[JobPost] = relationship(back_populates="checks")
    candidate: Mapped[User] = relationship(back_populates="checks")
    cv: Mapped[CvDocument] = relationship()
    matches: Mapped[list["SkillMatch"]] = relationship(back_populates="check", cascade="all, delete-orphan")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="check", cascade="all, delete-orphan")


class SkillMatch(Base):
    __tablename__ = "skill_matches"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int | None] = mapped_column(ForeignKey("applications.id"), nullable=True, index=True)
    check_id: Mapped[int | None] = mapped_column(ForeignKey("compatibility_checks.id"), nullable=True, index=True)
    label: Mapped[str] = mapped_column(String(80))
    kind: Mapped[str] = mapped_column(String(20))
    bucket: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20))
    points: Mapped[float] = mapped_column(Float)
    similarity: Mapped[float] = mapped_column(Float, default=0)
    excerpt: Mapped[str] = mapped_column(Text, default="")

    application: Mapped[Application | None] = relationship(back_populates="matches")
    check: Mapped[CompatibilityCheck | None] = relationship(back_populates="matches")


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id"), index=True)
    text: Mapped[str] = mapped_column(Text)
    basis: Mapped[str] = mapped_column(String(80), default="")
    category: Mapped[str] = mapped_column(String(40), default="parcours")
    justification: Mapped[str] = mapped_column(Text, default="")

    application: Mapped[Application] = relationship(back_populates="questions")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int | None] = mapped_column(ForeignKey("applications.id"), nullable=True, index=True)
    check_id: Mapped[int | None] = mapped_column(ForeignKey("compatibility_checks.id"), nullable=True, index=True)
    text: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(40), default="competence")
    priority: Mapped[int] = mapped_column(default=1)

    application: Mapped[Application | None] = relationship(back_populates="recommendations")
    check: Mapped[CompatibilityCheck | None] = relationship(back_populates="recommendations")
