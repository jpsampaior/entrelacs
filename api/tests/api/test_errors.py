from typing import Annotated

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field

from wellbeing.config import Settings
from wellbeing.errors import AppError, ErrorCode
from wellbeing.main import create_app


class EchoBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answer: Annotated[int, Field(ge=0, le=10)]


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    app = create_app(settings)

    @app.post("/test/echo")
    def echo(body: EchoBody) -> EchoBody:
        return body

    @app.get("/test/app-error")
    def app_error() -> None:
        raise AppError(409, ErrorCode.NO_DRAFT, "There is no draft to submit.")

    @app.get("/test/crash")
    def crash() -> None:
        raise RuntimeError("secret detail")

    return app


def test_unknown_route_returns_not_found_envelope(client: TestClient) -> None:
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"code": "NOT_FOUND", "message": "Not found."}


def test_app_error_uses_its_status_and_code(app: FastAPI) -> None:
    response = TestClient(app).get("/test/app-error")

    assert response.status_code == 409
    assert response.json() == {
        "code": "NO_DRAFT",
        "message": "There is no draft to submit.",
    }


def test_validation_error_names_field_without_echoing_value(app: FastAPI) -> None:
    response = TestClient(app).post("/test/echo", json={"answer": 98765})

    assert response.status_code == 422
    assert response.json() == {
        "code": "INVALID_INPUT",
        "message": "Invalid value for 'answer'.",
    }
    assert "98765" not in response.text


def test_unknown_body_field_is_rejected(app: FastAPI) -> None:
    response = TestClient(app).post("/test/echo", json={"answer": 1, "userId": "x"})

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_INPUT"


def test_unexpected_error_returns_internal_without_details(app: FastAPI) -> None:
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get("/test/crash")

    assert response.status_code == 500
    assert response.json() == {
        "code": "INTERNAL",
        "message": "Something went wrong. Try again later.",
    }
    assert "secret detail" not in response.text
