from typing import Annotated

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True, extra="ignore")

    database_url: str
    jwt_secret: Annotated[SecretStr, Field(min_length=32)]
    session_hours: Annotated[int, Field(gt=0)] = 8
    cookie_secure: bool = True
    reporting_month: Annotated[str, Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")] = (
        "2026-12"
    )
    expose_docs: bool = False


def load_settings() -> Settings:
    # Values come from the environment; pyright cannot see that.
    return Settings()  # pyright: ignore[reportCallIssue]
