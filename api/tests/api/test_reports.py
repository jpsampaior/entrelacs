from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from tests.factories import (
    KNOWN_PLAINTEXT,
    known_hash,
    log_in,
    make_draft,
    make_employee,
    make_hr,
    make_organization,
    make_submitted,
    make_team,
)
from wellbeing.checkins.scoring import round_half_up
from wellbeing.models import Checkin, CheckinStatus, Organization, Team, User
from wellbeing.seed import seed

DEC_10 = datetime(2026, 12, 10, 9, tzinfo=UTC)
DEC_20 = datetime(2026, 12, 20, 9, tzinfo=UTC)
NOV_30_LATE = datetime(2026, 11, 30, 23, 59, 59, tzinfo=UTC)
JAN_1 = datetime(2027, 1, 1, tzinfo=UTC)

SUMMARY_KEYS = {
    "reportingMonth",
    "scope",
    "eligibleEmployees",
    "respondents",
    "participationPercent",
    "averageScore",
    "averageWithheld",
}


@pytest.fixture
def organization(db_session: Session) -> Organization:
    return make_organization(db_session)


@pytest.fixture
def team(db_session: Session, organization: Organization) -> Team:
    return make_team(db_session, organization)


@pytest.fixture
def client(
    db_client: TestClient, db_session: Session, organization: Organization
) -> TestClient:
    log_in(db_client, make_hr(db_session, organization, can_log_in=True))
    return db_client


def summary(client: TestClient, team: Team | None = None) -> dict[str, Any]:
    params = {"teamId": str(team.id)} if team else None
    response = client.get("/api/reports/summary", params=params)
    assert response.status_code == 200
    return response.json()


def test_summary_has_exactly_the_aggregate_keys(
    client: TestClient, db_session: Session, team: Team
) -> None:
    for _ in range(5):
        make_submitted(db_session, make_employee(db_session, team), submitted_at=DEC_10)

    body = summary(client, team)

    assert set(body) == SUMMARY_KEYS
    assert body["scope"] == {"type": "team", "name": team.name}
    assert body["reportingMonth"] == "2026-12"


def test_latest_submission_in_the_month_counts_once(
    client: TestClient, db_session: Session, team: Team
) -> None:
    repeat = make_employee(db_session, team)
    make_submitted(db_session, repeat, Decimal("10.0"), DEC_10)
    make_submitted(db_session, repeat, Decimal("90.0"), DEC_20)
    for _ in range(4):
        make_submitted(
            db_session, make_employee(db_session, team), Decimal("50.0"), DEC_10
        )

    body = summary(client, team)

    assert body["respondents"] == 5
    assert body["averageScore"] == 58.0


def test_drafts_and_other_months_do_not_count(
    client: TestClient, db_session: Session, team: Team
) -> None:
    make_draft(db_session, make_employee(db_session, team), 1, 1, 1)
    make_submitted(
        db_session, make_employee(db_session, team), submitted_at=NOV_30_LATE
    )
    make_submitted(db_session, make_employee(db_session, team), submitted_at=JAN_1)
    make_submitted(db_session, make_employee(db_session, team), submitted_at=DEC_10)

    body = summary(client, team)

    assert (body["eligibleEmployees"], body["respondents"]) == (4, 1)
    assert body["participationPercent"] == 25.0
    assert (body["averageScore"], body["averageWithheld"]) == (None, True)


def test_hr_users_are_not_eligible(
    client: TestClient, db_session: Session, organization: Organization, team: Team
) -> None:
    make_employee(db_session, team)

    body = summary(client)

    assert body["scope"]["type"] == "organization"
    assert body["eligibleEmployees"] == 1


def test_team_without_employees(client: TestClient, team: Team) -> None:
    body = summary(client, team)

    assert body["eligibleEmployees"] == 0
    assert body["participationPercent"] is None
    assert body["averageWithheld"] is True


def test_other_organizations_are_invisible(
    client: TestClient, db_session: Session, team: Team
) -> None:
    other_team = make_team(db_session, make_organization(db_session))
    for _ in range(5):
        make_submitted(
            db_session, make_employee(db_session, other_team), submitted_at=DEC_10
        )

    teams = client.get("/api/reports/teams").json()
    assert teams == [{"id": str(team.id), "name": team.name}]
    assert summary(client)["eligibleEmployees"] == 0
    response = client.get("/api/reports/summary", params={"teamId": str(other_team.id)})
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_unknown_or_malformed_team_id(client: TestClient) -> None:
    unknown = "0193c1b4-0000-7000-8000-000000000000"
    assert client.get(f"/api/reports/summary?teamId={unknown}").status_code == 404
    malformed = client.get("/api/reports/summary?teamId=abc")
    assert malformed.status_code == 422
    assert malformed.json()["message"] == "Invalid value for 'teamId'."


@pytest.mark.parametrize("path", ["/api/reports/teams", "/api/reports/summary"])
def test_employees_are_forbidden(
    db_client: TestClient, db_session: Session, team: Team, path: str
) -> None:
    log_in(db_client, make_employee(db_session, team, can_log_in=True))

    response = db_client.get(path)

    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"


def test_reports_require_a_session(db_client: TestClient) -> None:
    assert db_client.get("/api/reports/summary").status_code == 401


def _expected_average(session: Session, team_name: str) -> float | None:
    """Independent check of the SQL: latest December submission per user, in Python."""
    rows = session.execute(
        select(Checkin.user_id, Checkin.submitted_at, Checkin.score)
        .join(User, User.id == Checkin.user_id)
        .join(Team, Team.id == User.team_id)
        .where(
            Team.name == team_name,
            Checkin.status == CheckinStatus.SUBMITTED,
            Checkin.submitted_at >= datetime(2026, 12, 1, tzinfo=UTC),
        )
    ).all()
    latest: dict[object, tuple[datetime, Decimal]] = {}
    for user_id, submitted_at, score in rows:
        assert submitted_at is not None and score is not None
        if user_id not in latest or submitted_at > latest[user_id][0]:
            latest[user_id] = (submitted_at, score)
    if len(latest) < 5:
        return None
    total = sum((score for _, score in latest.values()), Decimal(0))
    return float(round_half_up(total / len(latest)))


def test_seeded_teams_report_the_documented_numbers(
    db_client: TestClient, db_session: Session
) -> None:
    seed(db_session, known_hash(), "2026-12", datetime(2026, 12, 19, 12, tzinfo=UTC))
    response = db_client.post(
        "/api/auth/login",
        json={"email": "hr@acme.test", "password": KNOWN_PLAINTEXT},
    )
    assert response.status_code == 200
    teams = {t["name"]: t["id"] for t in db_client.get("/api/reports/teams").json()}

    def row(name: str) -> tuple[Any, ...]:
        body = db_client.get(
            "/api/reports/summary", params={"teamId": teams[name]}
        ).json()
        return (
            body["eligibleEmployees"],
            body["respondents"],
            body["participationPercent"],
            body["averageWithheld"],
        )

    assert list(teams) == ["Engineering", "Legal", "Sales", "Support"]
    assert row("Engineering") == (8, 6, 75.0, False)
    assert row("Sales") == (5, 3, 60.0, True)
    assert row("Support") == (4, 0, 0.0, True)
    assert row("Legal") == (0, 0, None, True)
    engineering = db_client.get(
        "/api/reports/summary", params={"teamId": teams["Engineering"]}
    ).json()
    assert engineering["averageScore"] == _expected_average(db_session, "Engineering")
    organization = db_client.get("/api/reports/summary").json()
    assert organization["scope"] == {"type": "organization", "name": "Acme Logistics"}
    assert (organization["eligibleEmployees"], organization["respondents"]) == (17, 9)
    assert organization["participationPercent"] == 52.9
