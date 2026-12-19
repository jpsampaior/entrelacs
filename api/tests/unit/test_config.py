import pytest
from pydantic import SecretStr, ValidationError

from wellbeing.config import Settings, load_settings


def test_settings_refuse_short_jwt_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(database_url="postgresql+psycopg://x", jwt_secret=SecretStr("short"))


def test_settings_refuse_invalid_reporting_month() -> None:
    with pytest.raises(ValidationError):
        Settings(
            database_url="postgresql+psycopg://x",
            jwt_secret=SecretStr("x" * 32),
            reporting_month="2026-13",
        )


def test_load_settings_fails_when_required_values_are_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)

    with pytest.raises(ValidationError):
        load_settings()


def test_validation_errors_hide_input(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://x")
    monkeypatch.setenv("JWT_SECRET", "leaked-but-too-short")

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert "leaked-but-too-short" not in str(error.value)
