"""Point d'entrée pour servir SmartHire et son interface sur une même origine."""

import os
from pathlib import Path, PurePosixPath

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from app.application import create_app
from app.config import BACKEND_DIR

DEFAULT_DIST = BACKEND_DIR.parent / "frontend" / "dist"
API_NAMESPACES = frozenset(
    "api applications assistant auth docs health jobs me metrics "
    "openapi.json predict redoc".split()
)


def create_web_app(frontend_dist: Path) -> FastAPI:
    app = create_app(api_alias=True)
    static = StaticFiles(directory=frontend_dist, check_dir=False)

    @app.exception_handler(404)
    async def serve_frontend(request: Request, exc: HTTPException) -> Response:
        path = request.url.path.lstrip("/")
        namespace = path.partition("/")[0]
        if request.method not in ("GET", "HEAD") or namespace in API_NAMESPACES:
            return await http_exception_handler(request, exc)

        try:
            static_path = static.get_path(request.scope)
            return await static.get_response(static_path, request.scope)
        except HTTPException as static_error:
            if static_error.status_code != 404:
                return await http_exception_handler(request, static_error)

        # Une ressource manquante ne doit pas recevoir le HTML de React.
        if path and (
            namespace == "assets"
            or PurePosixPath(path).suffix
            or "text/html" not in request.headers.get("accept", "")
        ):
            return await http_exception_handler(request, exc)

        try:
            return await static.get_response("index.html", request.scope)
        except HTTPException as index_error:
            if index_error.status_code != 404:
                return await http_exception_handler(request, index_error)
            return JSONResponse({"detail": "Frontend build not found"}, status_code=503)

    return app


app = create_web_app(Path(os.environ.get("FRONTEND_DIST", str(DEFAULT_DIST))))
