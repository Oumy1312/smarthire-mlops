"""Point d'entrée HTTP."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.database import SessionLocal, ensure_schema
from app.metrics_memory import register_windows_memory
from app.routers import applications, assistant, auth, jobs, predict
from app.services.retention import purge_and_unlink

register_windows_memory()


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_schema()
    db = SessionLocal()
    try:
        purge_and_unlink(db)
    finally:
        db.close()
    yield


app = FastAPI(title="SmartHire", version="0.3.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(assistant.router)
app.include_router(predict.router)


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "SmartHire API"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


Instrumentator().instrument(app).expose(app, endpoint="/metrics")
