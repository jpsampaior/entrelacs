import base64
import json
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.orm import Session

from tests.factories import (
    KNOWN_PLAINTEXT,
    make_employee,
    make_hr,
    make_organization,
    make_team,
)
from wellbeing.auth.deps import Employee, HrUser
from wellbeing.auth.service import create_token
from wellbeing.config import Settings
from wellbeing.models import User


@pytest.fixture
def employee(db_session: Session) -> User:
    team = make_team(db_session, make_organization(db_session))
    return make_employee(db_session, team, can_log_in=True)


@pytest.fixture
def hr(db_session: Session) -> User:
    return make_hr(db_session, make_organization(db_session), can_log_in=True)


def _login(client: TestClient, email: str, secret: str = KNOWN_PLAINTEXT) -> None:
    response = client.post("/api/auth/login", json={"email": email, "password": secret})
    assert response.status_code == 200


def test_login_sets_http_only_session_cookie(
    db_client: TestClient, employee: User
) -> None:
    response = db_client.post(
        "/api/auth/login", json={"email": employee.email, "password": KNOWN_PLAINTEXT}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "employee"
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("session=")
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie


def test_login_email_is_case_insensitive(db_client: TestClient, employee: User) -> None:
    _login(db_client, f"  {employee.email.upper()} ")


def test_wrong_password_and_unknown_email_get_the_same_response(
    db_client: TestClient, employee: User
) -> None:
    wrong = db_client.post(
        "/api/auth/login", json={"email": employee.email, "password": "wrong"}
    )
    unknown = db_client.post(
        "/api/auth/login",
        json={"email": "nobody@example.test", "password": KNOWN_PLAINTEXT},
    )

    assert wrong.status_code == unknown.status_code == 401
    assert (
        wrong.json()
        == unknown.json()
        == {
            "code": "INVALID_CREDENTIALS",
            "message": "Email or password is incorrect.",
        }
    )
    assert "set-cookie" not in wrong.headers


def test_login_rejects_form_encoded_body(db_client: TestClient, employee: User) -> None:
    response = db_client.post(
        "/api/auth/login",
        data={"email": employee.email, "password": KNOWN_PLAINTEXT},
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_INPUT"


def test_me_returns_the_signed_in_user(db_client: TestClient, employee: User) -> None:
    _login(db_client, employee.email)

    response = db_client.get("/api/auth/me")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"id", "fullName", "role", "organizationName", "teamName"}
    assert body["id"] == str(employee.id)
    assert body["teamName"] is not None


def test_me_without_cookie_is_unauthenticated(db_client: TestClient) -> None:
    response = db_client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHENTICATED"


def test_tampered_cookie_is_unauthenticated(
    db_client: TestClient, employee: User, settings: Settings
) -> None:
    token = create_token(employee.id, settings, datetime.now(UTC))
    db_client.cookies.set("session", token[:-2] + "xx")

    assert db_client.get("/api/auth/me").status_code == 401


def test_token_signed_with_another_secret_is_unauthenticated(
    db_client: TestClient, employee: User, settings: Settings
) -> None:
    other = settings.model_copy(update={"jwt_secret": SecretStr("o" * 40)})
    db_client.cookies.set(
        "session", create_token(employee.id, other, datetime.now(UTC))
    )

    assert db_client.get("/api/auth/me").status_code == 401


def test_expired_cookie_is_unauthenticated(
    db_client: TestClient, employee: User, settings: Settings
) -> None:
    issued = datetime.now(UTC) - timedelta(hours=settings.session_hours + 1)
    db_client.cookies.set("session", create_token(employee.id, settings, issued))

    assert db_client.get("/api/auth/me").status_code == 401


def test_token_carries_only_subject_and_times(
    employee: User, settings: Settings
) -> None:
    token = create_token(employee.id, settings, datetime.now(UTC))

    payload = token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))

    assert set(claims) == {"sub", "iat", "exp"}


def test_logout_clears_the_cookie(db_client: TestClient, employee: User) -> None:
    _login(db_client, employee.email)

    response = db_client.post("/api/auth/logout")

    assert response.status_code == 204
    assert 'session=""' in response.headers["set-cookie"]
    assert db_client.get("/api/auth/me").status_code == 401


@pytest.fixture
def guarded_client(db_app: FastAPI) -> TestClient:
    @db_app.get("/test/employee-only")
    def employee_only(user: Employee) -> dict[str, str]:
        return {"role": user.role}

    @db_app.get("/test/hr-only")
    def hr_only(user: HrUser) -> dict[str, str]:
        return {"role": user.role}

    return TestClient(db_app)


def test_hr_user_is_forbidden_on_employee_routes(
    guarded_client: TestClient, hr: User
) -> None:
    _login(guarded_client, hr.email)

    response = guarded_client.get("/test/employee-only")

    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"


def test_employee_is_forbidden_on_hr_routes(
    guarded_client: TestClient, employee: User
) -> None:
    _login(guarded_client, employee.email)

    assert guarded_client.get("/test/hr-only").status_code == 403


def test_role_guards_require_a_session(guarded_client: TestClient) -> None:
    assert guarded_client.get("/test/employee-only").status_code == 401
    assert guarded_client.get("/test/hr-only").status_code == 401
