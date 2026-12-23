import os
from pathlib import Path

# La base locale reste dans le dossier backend, quel que soit le répertoire de lancement.
BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE = BACKEND_DIR / "smarthire.db"


def database_url() -> str:
    """SQLite en développement. Une URL PostgreSQL pourra remplacer cette valeur en production."""
    return os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DATABASE.as_posix()}")


def jwt_secret() -> str:
    return os.getenv("JWT_SECRET", "dev-only-change-this-secret-before-any-share")


def jwt_hours() -> int:
    return int(os.getenv("JWT_HOURS", "12"))


def retention_days() -> int:
    """Durée de conservation des CV, candidatures et tests. 24 mois par défaut."""
    return int(os.getenv("SMART_HIRE_RETENTION_DAYS", "730"))


def data_dir() -> Path:
    """CV déposés et exports locaux. En Docker, DATA_DIR pointe vers le volume."""
    raw = os.getenv("DATA_DIR")
    return Path(raw) if raw else BACKEND_DIR / "data"
