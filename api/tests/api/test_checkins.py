from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import (
    log_in,
    make_draft,
    make_employee,
    make_hr,
    make_organization,
    make_submitted,
    make_team,
)
from wellbeing.models import Team, User

EMPTY = {"connected": None, "supported": None, "workload": None}
COMPLETE = {"connected": 7, "supported": 8, "workload": 8}


@pytest.fixture
def team(db_session: Session) -> Team:
    return make_team(db_session, make_organization(db_session))


@pytest.fixture
def employee(db_session: Session, team: Team) -> User:
    return make_employee(db_session, team, can_log_in=True)


@pytest.fixture
def client(db_client: TestClient, employee: User) -> TestClient:
    log_in(db_client, employee)
    return db_client


def test_no_draft_returns_null(client: TestClient) -> None:
    response = client.get("/api/checkins/draft")

    assert response.status_code == 200
    assert response.json() == {"draft": None}


def test_partial_draft_is_saved_and_resumed(client: TestClient) -> None:
    saved = client.put("/api/checkins/draft", json={**EMPTY, "connected": 4})

    assert saved.status_code == 200
    resumed = client.get("/api/checkins/draft").json()["draft"]
    assert resumed["id"] == saved.json()["id"]
    assert (resumed["connected"], resumed["supported"], resumed["workload"]) == (
        4,
        None,
        None,
    )
    assert set(resumed) == {"id", "connected", "supported", "workload", "updatedAt"}


def test_saving_again_updates_the_same_draft(client: TestClient) -> None:
    first = client.put("/api/checkins/draft", json={**EMPTY, "connected": 4}).json()
    second = client.put("/api/checkins/draft", json={**EMPTY, "supported": 9}).json()

    assert second["id"] == first["id"]
    assert (second["connected"], second["supported"]) == (None, 9)


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ({**EMPTY, "workload": 11}, "Invalid value for 'workload'."),
        ({**EMPTY, "connected": -1}, "Invalid value for 'connected'."),
        ({"connected": 3, "supported": 3}, "Invalid value for 'workload'."),
    ],
)
def test_invalid_answers_are_rejected(
    client: TestClient, body: dict[str, int | None], message: str
) -> None:
    response = client.put("/api/checkins/draft", json=body)

    assert response.status_code == 422
    assert response.json() == {"code": "INVALID_INPUT", "message": message}


def test_draft_rejects_fields_outside_the_answers(client: TestClient) -> None:
    response = client.put(
        "/api/checkins/draft", json={**COMPLETE, "score": 100, "userId": "x"}
    )

    assert response.status_code == 422


def test_incomplete_draft_cannot_be_submitted(client: TestClient) -> None:
    client.put("/api/checkins/draft", json={**COMPLETE, "workload": None})

    response = client.post("/api/checkins/draft/submit")

    assert response.status_code == 422
    assert response.json()["code"] == "INCOMPLETE_CHECKIN"
    assert client.get("/api/checkins/draft").json()["draft"] is not None


def test_submit_scores_on_the_server_and_closes_the_draft(client: TestClient) -> None:
    draft_id = client.put("/api/checkins/draft", json=COMPLETE).json()["id"]

    response = client.post("/api/checkins/draft/submit")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == draft_id
    assert body["score"] == 76.7
    assert set(body) == {
        "id",
        "connected",
        "supported",
        "workload",
        "score",
        "submittedAt",
    }
    assert client.get("/api/checkins/draft").json() == {"draft": None}
    assert client.get(f"/api/checkins/{draft_id}").json() == body


def test_second_submit_gets_no_draft_conflict(client: TestClient) -> None:
    client.put("/api/checkins/draft", json=COMPLETE)
    client.post("/api/checkins/draft/submit")

    response = client.post("/api/checkins/draft/submit")

    assert response.status_code == 409
    assert response.json()["code"] == "NO_DRAFT"


def test_submit_without_draft_gets_no_draft_conflict(client: TestClient) -> None:
    assert client.post("/api/checkins/draft/submit").status_code == 409


def test_new_draft_after_submit_leaves_the_submitted_one_unchanged(
    client: TestClient,
) -> None:
    client.put("/api/checkins/draft", json=COMPLETE)
    submitted = client.post("/api/checkins/draft/submit").json()

    new_draft = client.put("/api/checkins/draft", json={**EMPTY, "connected": 0})

    assert new_draft.json()["id"] != submitted["id"]
    assert client.get(f"/api/checkins/{submitted['id']}").json() == submitted


def test_history_lists_own_submitted_checkins_newest_first(
    client: TestClient, db_session: Session, employee: User, team: Team
) -> None:
    now = datetime.now(UTC)
    older = make_submitted(
        db_session, employee, Decimal("40.0"), now - timedelta(days=2)
    )
    newer = make_submitted(
        db_session, employee, Decimal("60.0"), now - timedelta(days=1)
    )
    make_draft(db_session, employee, connected=1)
    make_submitted(db_session, make_employee(db_session, team))

    response = client.get("/api/checkins")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [str(newer.id), str(older.id)]
    assert response.json()[0] == {
        "id": str(newer.id),
        "submittedAt": response.json()[0]["submittedAt"],
        "score": 60.0,
    }


def test_another_employees_checkin_is_not_found(
    client: TestClient, db_session: Session, team: Team
) -> None:
    colleague = make_employee(db_session, team)
    theirs = make_submitted(db_session, colleague)

    response = client.get(f"/api/checkins/{theirs.id}")

    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_own_draft_is_not_readable_as_a_checkin(
    client: TestClient, db_session: Session, employee: User
) -> None:
    draft = make_draft(db_session, employee, connected=2)

    assert client.get(f"/api/checkins/{draft.id}").status_code == 404


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/checkins"),
        ("GET", "/api/checkins/draft"),
        ("PUT", "/api/checkins/draft"),
        ("POST", "/api/checkins/draft/submit"),
        ("GET", "/api/checkins/0193c1b4-0000-7000-8000-000000000000"),
    ],
)
def test_hr_users_are_forbidden_on_checkin_routes(
    db_client: TestClient, db_session: Session, method: str, path: str
) -> None:
    log_in(db_client, make_hr(db_session, make_organization(db_session), True))

    response = db_client.request(method, path, json=EMPTY)

    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"


def test_checkin_routes_require_a_session(db_client: TestClient) -> None:
    assert db_client.get("/api/checkins/draft").status_code == 401
    assert db_client.put("/api/checkins/draft", json=EMPTY).status_code == 401
