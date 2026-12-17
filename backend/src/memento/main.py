"""Application factory: API under /api, the built frontend everywhere else."""

from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware

from memento.auth import require_auth
from memento.config import Settings, get_settings
from memento.routers import auth, extras, goals, journal, profile, stats, timeline


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    # No interactive documentation: it would be the only page readable without a session.
    app = FastAPI(title="Memento", docs_url=None, redoc_url=None, openapi_url=None)
    app.dependency_overrides[get_settings] = lambda: settings
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        session_cookie="memento_session",
        max_age=settings.session_days * 24 * 3600,
        same_site="strict",
        https_only=settings.cookie_secure,
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth.router)
    for module in (profile, stats, timeline, journal, goals, extras):
        app.include_router(module.router, dependencies=[Depends(require_auth)])

    if settings.static_dir is not None:
        _serve_frontend(app, settings.static_dir.resolve())
    return app


def _serve_frontend(app: FastAPI, static_dir: Path) -> None:
    index = static_dir / "index.html"

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status.HTTP_404_NOT_FOUND)
        try:
            candidate = (static_dir / path).resolve()
            if candidate.is_file() and candidate.is_relative_to(static_dir):
                return FileResponse(candidate)
        except (OSError, ValueError):
            pass  # null byte or over-long name: not a file, fall through to the app
        # Single-page application: unknown paths are client-side routes.
        return FileResponse(index, headers={"Cache-Control": "no-cache"})
