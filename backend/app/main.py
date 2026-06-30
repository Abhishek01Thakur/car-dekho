"""FastAPI application factory for CarCompass AI.

Request flow (see ``docs/architecture.md``):
    Next.js → NGINX → FastAPI → Business Services → AI Layer → LLM / Qdrant

Routers are mounted here as each domain phase lands. Health endpoints exist from
Phase 0 so the container / CI smoke tests have something to probe.
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.logging import configure_logging, log_request
from app.core.rate_limit import RateLimitMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup / shutdown hooks (DB engine warmup, cache, Qdrant) attach here in
    # later phases. Kept minimal so the app boots without external services.
    configure_logging("DEBUG" if settings.debug else "INFO")
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RateLimitMiddleware)

    @app.middleware("http")
    async def request_logging(request: Request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        log_request(
            request.method,
            request.url.path,
            response.status_code,
            (time.perf_counter() - started) * 1000,
        )
        return response

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/health/ready", tags=["health"])
    async def health_ready() -> dict[str, str]:
        """Readiness probe. Dependency checks (DB/Redis/Qdrant) added later."""
        return {"status": "ready"}

    _mount_routers(app)
    return app


def _mount_routers(app: FastAPI) -> None:
    """Attach domain routers. Populated as phases are implemented."""
    from app.api.routers import advisor, analysis, auth, cars, report, users

    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(cars.router)
    app.include_router(advisor.router)
    app.include_router(analysis.router)
    app.include_router(report.router)


app = create_app()
