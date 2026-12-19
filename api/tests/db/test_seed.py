from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from tests.factories import FAKE_HASH
from wellbeing.models import Checkin, CheckinStatus, Team, User, UserRole
from wellbeing.seed import month_start, seed

NOW = datetime(2026, 12, 19, 12, tzinfo=UTC)


def _counts(session: Session) -> dict[str, tuple[int, ...]]:
    """Per team: employees, submitters in month, submissions in month, drafts."""
    start = month_start("2026-12")
    in_month = (Checkin.status == CheckinStatus.SUBMITTED) & (
        Checkin.submitted_at >= start
    )
    rows = session.execute(
        select(
            Team.name,
            func.count(func.distinct(User.id)),
            func.count(func.distinct(Checkin.user_id)).filter(in_month),
            func.count(Checkin.id).filter(in_month),
            func.count(Checkin.id).filter(Checkin.status == CheckinStatus.DRAFT),
        )
        .outerjoin(User, User.team_id == Team.id)
        .outerjoin(Checkin, Checkin.user_id == User.id)
        .group_by(Team.name)
    ).all()
    return {name: tuple(counts) for name, *counts in rows}


def test_seed_matches_the_documented_scenarios(db_session: Session) -> None:
    seed(db_session, FAKE_HASH, "2026-12", NOW)

    assert _counts(db_session) == {
        "Engineering": (8, 6, 7, 0),
        "Sales": (5, 3, 3, 0),
        "Support": (4, 0, 0, 2),
        "Legal": (0, 0, 0, 0),
        "Design": (7, 5, 5, 0),
        "Operations": (6, 4, 4, 0),
        "Finance": (3, 0, 0, 0),
    }
    hr_users = db_session.scalars(select(User).where(User.role == UserRole.HR))
    assert sorted(user.email for user in hr_users) == ["hr@acme.test", "hr@globex.test"]


def test_seed_is_idempotent_and_never_dates_in_the_future(db_session: Session) -> None:
    seed(db_session, FAKE_HASH, "2026-12", NOW)
    seed(db_session, FAKE_HASH, "2026-12", NOW)

    assert db_session.scalar(select(func.count(User.id))) == 35
    latest = db_session.scalar(select(func.max(Checkin.submitted_at)))
    assert latest is not None
    assert latest <= NOW
