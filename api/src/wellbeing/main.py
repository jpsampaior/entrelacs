from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from wellbeing.config import Settings, load_settings
from wellbeing.errors import register_error_handlers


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
    register_error_handlers(app)

    @app.get("/health")
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    return app
