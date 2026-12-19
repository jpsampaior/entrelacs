from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from wellbeing.auth.router import router as auth_router
from wellbeing.checkins.router import router as checkins_router
from wellbeing.config import Settings, load_settings
from wellbeing.db import create_db_engine, create_session_factory
from wellbeing.errors import register_error_handlers
from wellbeing.reports.router import router as reports_router


class HealthResponse(BaseModel):
    status: Literal["ok"]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    docs = settings.expose_docs
    app = FastAPI(
        title="Wellbeing Portal API",
        docs_url="/api/docs" if docs else None,
        redoc_url=None,
        openapi_url="/api/openapi.json" if docs else None,
    )
    app.state.settings = settings
    app.state.session_factory = create_session_factory(
        create_db_engine(settings.database_url)
    )
    register_error_handlers(app)
    app.include_router(auth_router)
    app.include_router(checkins_router)
    app.include_router(reports_router)

    @app.get("/health")
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    return app
