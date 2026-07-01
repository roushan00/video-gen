"""Application factory."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.v1.routes import health, projects
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging


def create_app() -> FastAPI:
    setup_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, docs_url="/docs" if settings.env != "prod" else None)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"] if settings.env == "local" else [],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")
    app.include_router(health.router)
    app.include_router(projects.router, prefix="/api/v1")
    os.makedirs(settings.media_dir, exist_ok=True)
    app.mount("/media", StaticFiles(directory=settings.media_dir), name="media")
    return app


app = create_app()
