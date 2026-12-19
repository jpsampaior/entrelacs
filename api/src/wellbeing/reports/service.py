import uuid
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from wellbeing.errors import NotFoundError
from wellbeing.models import (
    Checkin,
    CheckinStatus,
    Organization,
    Team,
    User,
    UserRole,
)
from wellbeing.reports.aggregation import Aggregate, aggregate, month_window


def list_teams(session: Session, hr: User) -> Sequence[Team]:
    return session.scalars(
        select(Team)
        .where(Team.organization_id == hr.organization_id)
        .order_by(Team.name)
    ).all()


def organization_name(session: Session, hr: User) -> str:
    return session.execute(
        select(Organization.name).where(Organization.id == hr.organization_id)
    ).scalar_one()


def get_team(session: Session, hr: User, team_id: uuid.UUID) -> Team:
    # A team of another organization is reported as missing, not forbidden.
    team = session.scalar(
        select(Team).where(
            Team.id == team_id, Team.organization_id == hr.organization_id
        )
    )
    if team is None:
        raise NotFoundError
    return team


def summarize(
    session: Session, hr: User, team: Team | None, reporting_month: str
) -> Aggregate:
    in_scope: ColumnElement[bool] = (
        User.team_id == team.id if team else User.organization_id == hr.organization_id
    )
    eligible = select(User.id).where(User.role == UserRole.EMPLOYEE, in_scope)
    eligible_count = session.scalar(
        select(func.count()).select_from(eligible.subquery())
    )

    start, end = month_window(reporting_month)
    # Latest submitted check-in per eligible employee inside the month.
    latest = (
        select(Checkin.score)
        .where(
            Checkin.user_id.in_(eligible),
            Checkin.status == CheckinStatus.SUBMITTED,
            Checkin.submitted_at >= start,
            Checkin.submitted_at < end,
        )
        .ext(distinct_on(Checkin.user_id))
        .order_by(Checkin.user_id, Checkin.submitted_at.desc(), Checkin.id.desc())
    )
    scores: list[Decimal] = [
        score for score in session.scalars(latest) if score is not None
    ]
    return aggregate(eligible_count or 0, scores)
