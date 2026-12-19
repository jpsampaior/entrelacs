from datetime import UTC, datetime

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from tests.factories import (
    FAKE_HASH,
    make_draft,
    make_employee,
    make_hr,
    make_organization,
    make_submitted,
    make_team,
)
from wellbeing.models import Checkin, CheckinStatus, User, UserRole


def test_answer_outside_zero_to_ten_is_rejected(db_session: Session) -> None:
    employee = make_employee(
        db_session, make_team(db_session, make_organization(db_session))
    )

    with pytest.raises(IntegrityError, match="ck_checkins_connected_range"):
        make_draft(db_session, employee, connected=11)


def test_second_draft_for_same_employee_is_rejected(db_session: Session) -> None:
    employee = make_employee(
        db_session, make_team(db_session, make_organization(db_session))
    )
    make_draft(db_session, employee)

    with pytest.raises(IntegrityError, match="uq_checkins_one_draft_per_user"):
        make_draft(db_session, employee)


def test_draft_can_coexist_with_submitted_checkins(db_session: Session) -> None:
    employee = make_employee(
        db_session, make_team(db_session, make_organization(db_session))
    )
    make_submitted(db_session, employee)
    make_submitted(db_session, employee)

    make_draft(db_session, employee, connected=3)


def test_submitted_checkin_needs_every_answer_and_score(db_session: Session) -> None:
    employee = make_employee(
        db_session, make_team(db_session, make_organization(db_session))
    )
    db_session.add(
        Checkin(
            user_id=employee.id,
            status=CheckinStatus.SUBMITTED,
            connected=5,
            supported=5,
            workload=None,
            submitted_at=datetime.now(UTC),
        )
    )

    with pytest.raises(IntegrityError, match="ck_checkins_status_complete"):
        db_session.flush()


def test_draft_cannot_carry_a_submission_date(db_session: Session) -> None:
    employee = make_employee(
        db_session, make_team(db_session, make_organization(db_session))
    )
    db_session.add(
        Checkin(
            user_id=employee.id,
            status=CheckinStatus.DRAFT,
            submitted_at=datetime.now(UTC),
        )
    )

    with pytest.raises(IntegrityError, match="ck_checkins_status_complete"):
        db_session.flush()


def test_employee_without_team_is_rejected(db_session: Session) -> None:
    organization = make_organization(db_session)
    db_session.add(
        User(
            email="no-team@example.test",
            password_hash=FAKE_HASH,
            full_name="No Team",
            role=UserRole.EMPLOYEE,
            organization_id=organization.id,
        )
    )

    with pytest.raises(IntegrityError, match="ck_users_team_by_role"):
        db_session.flush()


def test_hr_user_with_team_is_rejected(db_session: Session) -> None:
    team = make_team(db_session, make_organization(db_session))
    hr = make_hr(db_session, make_organization(db_session))
    hr.organization_id = team.organization_id
    hr.team_id = team.id

    with pytest.raises(IntegrityError, match="ck_users_team_by_role"):
        db_session.flush()


def test_user_team_must_belong_to_user_organization(db_session: Session) -> None:
    other_team = make_team(db_session, make_organization(db_session))
    organization = make_organization(db_session)
    db_session.add(
        User(
            email="cross-org@example.test",
            password_hash=FAKE_HASH,
            full_name="Cross Org",
            role=UserRole.EMPLOYEE,
            organization_id=organization.id,
            team_id=other_team.id,
        )
    )

    with pytest.raises(IntegrityError, match="fk_users_team_id_organization_id_teams"):
        db_session.flush()


def test_email_must_be_lowercase(db_session: Session) -> None:
    organization = make_organization(db_session)
    db_session.add(
        User(
            email="Mixed.Case@example.test",
            password_hash=FAKE_HASH,
            full_name="Mixed Case",
            role=UserRole.HR,
            organization_id=organization.id,
        )
    )

    with pytest.raises(IntegrityError, match="ck_users_email_lowercase"):
        db_session.flush()
