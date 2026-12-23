from collections.abc import Generator

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import database_url

SQLITE = database_url().startswith("sqlite")
CONNECT_ARGS = {"check_same_thread": False} if SQLITE else {}
engine = create_engine(database_url(), connect_args=CONNECT_ARGS)

if SQLITE:

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def ensure_schema() -> None:
    """Crée les tables, puis ajoute les colonnes manquantes sur une base déjà existante."""
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    boolean = "0" if engine.dialect.name == "sqlite" else "false"
    additions = {
        "applications": [
            ("interview_granted", f"BOOLEAN NOT NULL DEFAULT {boolean}"),
            ("interview_granted_at", "DATETIME"),
        ],
        "companies": [
            ("description", "TEXT DEFAULT ''"),
            ("weight_technical", "FLOAT"),
            ("weight_experience", "FLOAT"),
            ("weight_education", "FLOAT"),
            ("weight_soft", "FLOAT"),
            ("weight_semantic", "FLOAT"),
        ],
        "cv_documents": [("extracted_json", "TEXT DEFAULT ''")],
        "job_requirements": [("skill_type", "VARCHAR(20) DEFAULT 'technical'")],
        "interview_questions": [
            ("category", "VARCHAR(40) DEFAULT 'parcours'"),
            ("justification", "TEXT DEFAULT ''"),
        ],
        "recommendations": [
            ("kind", "VARCHAR(40) DEFAULT 'competence'"),
            ("priority", "INTEGER DEFAULT 1"),
        ],
    }
    statements: list[str] = []
    for table, columns in additions.items():
        if table not in inspector.get_table_names():
            continue
        present = {column["name"] for column in inspector.get_columns(table)}
        for name, definition in columns:
            if name not in present:
                statements.append(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
    if not statements:
        return
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
