"""API de démonstration Azure sans accès aux comptes ni aux CV."""

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.metrics_memory import register_windows_memory
from app.ml.model_io import get_model
from app.routers.predict import router

register_windows_memory()
app = FastAPI(title="SmartHire ML")
app.include_router(router)


@app.get("/")
def home():
    return {"message": "SmartHire API"}


@app.get("/health")
def health():
    get_model()
    return {"status": "ok"}


Instrumentator().instrument(app).expose(app, endpoint="/metrics")
