"""Point d'entrée HTTP."""

from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator, metrics

from app.database import SessionLocal, ensure_schema
from app.metrics_memory import register_windows_memory
from app.routers import applications, assistant, auth, jobs, predict
from app.services.retention import purge_and_unlink

# Register the HTTP collectors once, even if several app instances run in tests.
instrumentator = Instrumentator().add(metrics.default())


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_schema()
    db = SessionLocal()
    try:
        purge_and_unlink(db)
    finally:
        db.close()
    yield


api = APIRouter()
api.include_router(auth.router)
api.include_router(jobs.router)
api.include_router(applications.router)
api.include_router(assistant.router)
api.include_router(predict.router)


@api.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def create_app(*, api_alias: bool = False) -> FastAPI:
    register_windows_memory()
    app = FastAPI(title="SmartHire", version="0.3.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api)
    if api_alias:
        app.include_router(api, prefix="/api", include_in_schema=False)
    instrumentator.instrument(app).expose(app, endpoint="/metrics")
    return app
