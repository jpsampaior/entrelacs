import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from wellbeing.checkins.schemas import DraftAnswers
from wellbeing.checkins.scoring import compute_score
from wellbeing.errors import IncompleteCheckinError, NoDraftError, NotFoundError
from wellbeing.models import Checkin, CheckinStatus, User

IS_DRAFT = Checkin.status == CheckinStatus.DRAFT


def get_draft(session: Session, user: User) -> Checkin | None:
    return session.scalar(select(Checkin).where(Checkin.user_id == user.id, IS_DRAFT))


def save_draft(
    session: Session, user: User, answers: DraftAnswers, now: datetime
) -> Checkin:
    values = {
        "connected": answers.connected,
        "supported": answers.supported,
        "workload": answers.workload,
        "updated_at": now,
    }
    # One statement against the partial unique index, so concurrent first
    # saves still end with a single draft.
    statement = (
        insert(Checkin)
        .values(
            id=uuid.uuid7(),
            user_id=user.id,
            status=CheckinStatus.DRAFT,
            created_at=now,
            **values,
        )
        .on_conflict_do_update(
            index_elements=[Checkin.user_id],
            index_where=IS_DRAFT,
            set_=values,
        )
        .returning(Checkin)
        .execution_options(populate_existing=True)
    )
    return session.scalars(statement).one()


def submit_draft(session: Session, user: User, now: datetime) -> Checkin:
    # The row lock makes a concurrent or repeated submit find no draft (409).
    draft = session.scalar(
        select(Checkin).where(Checkin.user_id == user.id, IS_DRAFT).with_for_update()
    )
    if draft is None:
        raise NoDraftError
    if draft.connected is None or draft.supported is None or draft.workload is None:
        raise IncompleteCheckinError
    draft.score = compute_score(draft.connected, draft.supported, draft.workload)
    draft.status = CheckinStatus.SUBMITTED
    draft.submitted_at = now
    draft.updated_at = now
    session.flush()
    return draft


def list_submitted(session: Session, user: User) -> Sequence[Checkin]:
    return session.scalars(
        select(Checkin)
        .where(Checkin.user_id == user.id, Checkin.status == CheckinStatus.SUBMITTED)
        .order_by(Checkin.submitted_at.desc(), Checkin.id.desc())
    ).all()


def get_submitted(session: Session, user: User, checkin_id: uuid.UUID) -> Checkin:
    # Someone else's check-in is reported as missing, not forbidden.
    checkin = session.scalar(
        select(Checkin).where(
            Checkin.id == checkin_id,
            Checkin.user_id == user.id,
            Checkin.status == CheckinStatus.SUBMITTED,
        )
    )
    if checkin is None:
        raise NotFoundError
    return checkin
