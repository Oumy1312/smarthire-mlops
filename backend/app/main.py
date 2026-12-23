"""Point d'entrée de l'API de développement."""

from app.application import create_app

app = create_app()


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "SmartHire API"}
