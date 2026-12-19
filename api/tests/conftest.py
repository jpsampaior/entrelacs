import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from wellbeing.config import Settings
from wellbeing.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(
        database_url="postgresql+psycopg://unused",
        jwt_secret=SecretStr("test-secret-" + "x" * 32),
        cookie_secure=False,
    )


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))
