import uuid
from datetime import UTC, datetime
from decimal import Decimal
from functools import cache

from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from wellbeing.models import (
    Checkin,
    CheckinStatus,
    Organization,
    Team,
    User,
    UserRole,
)

FAKE_HASH = "not-a-real-hash"
KNOWN_PLAINTEXT = "correct-horse-battery"


@cache
def known_hash() -> str:
    return PasswordHash.recommended().hash(KNOWN_PLAINTEXT)


def _unique(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def make_organization(session: Session) -> Organization:
    organization = Organization(name=_unique("org"))
    session.add(organization)
    session.flush()
    return organization


def make_team(session: Session, organization: Organization) -> Team:
    team = Team(organization_id=organization.id, name=_unique("team"))
    session.add(team)
    session.flush()
    return team


def make_employee(session: Session, team: Team, can_log_in: bool = False) -> User:
    return _make_user(
        session, team.organization_id, UserRole.EMPLOYEE, team.id, can_log_in
    )


def make_hr(
    session: Session, organization: Organization, can_log_in: bool = False
) -> User:
    return _make_user(session, organization.id, UserRole.HR, None, can_log_in)


def _make_user(
    session: Session,
    organization_id: uuid.UUID,
    role: UserRole,
    team_id: uuid.UUID | None,
    can_log_in: bool,
) -> User:
    user = User(
        email=f"{_unique('user')}@example.test",
        password_hash=known_hash() if can_log_in else FAKE_HASH,
        full_name="Test User",
        role=role,
        organization_id=organization_id,
        team_id=team_id,
    )
    session.add(user)
    session.flush()
    return user


def make_draft(
    session: Session,
    user: User,
    connected: int | None = None,
    supported: int | None = None,
    workload: int | None = None,
) -> Checkin:
    checkin = Checkin(
        user_id=user.id,
        status=CheckinStatus.DRAFT,
        connected=connected,
        supported=supported,
        workload=workload,
    )
    session.add(checkin)
    session.flush()
    return checkin


def make_submitted(
    session: Session,
    user: User,
    score: Decimal = Decimal("50.0"),
    submitted_at: datetime | None = None,
) -> Checkin:
    checkin = Checkin(
        user_id=user.id,
        status=CheckinStatus.SUBMITTED,
        connected=5,
        supported=5,
        workload=5,
        score=score,
        submitted_at=submitted_at or datetime.now(UTC),
    )
    session.add(checkin)
    session.flush()
    return checkin


def log_in(client: TestClient, user: User) -> None:
    response = client.post(
        "/api/auth/login", json={"email": user.email, "password": KNOWN_PLAINTEXT}
    )
    assert response.status_code == 200
