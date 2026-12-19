from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session

from wellbeing.config import Settings, load_settings
from wellbeing.db import get_session
from wellbeing.main import create_app

API_DIR = Path(__file__).resolve().parent.parent
TEST_DATABASE = "wellbeing_test"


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


@pytest.fixture(scope="session")
def db_engine() -> Iterator[Engine]:
    server_url = make_url(load_settings().database_url)
    admin = create_engine(server_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(
            text(f"DROP DATABASE IF EXISTS {TEST_DATABASE} WITH (FORCE)")
        )
        connection.execute(text(f"CREATE DATABASE {TEST_DATABASE}"))
    admin.dispose()

    test_url = server_url.set(database=TEST_DATABASE)
    alembic_config = Config(API_DIR / "alembic.ini")
    # alembic.ini values go through configparser, which treats % as syntax.
    rendered_url = test_url.render_as_string(hide_password=False).replace("%", "%%")
    alembic_config.set_main_option("sqlalchemy.url", rendered_url)
    command.upgrade(alembic_config, "head")

    engine = create_engine(test_url)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Iterator[Session]:
    with db_engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        )
        try:
            yield session
        finally:
            session.close()
            transaction.rollback()


@pytest.fixture
def db_app(settings: Settings, db_session: Session) -> FastAPI:
    app = create_app(settings)

    def use_test_session() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_session] = use_test_session
    return app


@pytest.fixture
def db_client(db_app: FastAPI) -> TestClient:
    return TestClient(db_app)
