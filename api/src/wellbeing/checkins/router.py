import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends

from wellbeing.auth.deps import Employee, require_employee
from wellbeing.checkins import service
from wellbeing.checkins.schemas import (
    CheckinDetail,
    CheckinSummary,
    DraftAnswers,
    DraftEnvelope,
    DraftResponse,
)
from wellbeing.db import DbSession

router = APIRouter(
    prefix="/api/checkins",
    tags=["checkins"],
    dependencies=[Depends(require_employee)],
)


@router.get("")
def list_checkins(user: Employee, session: DbSession) -> list[CheckinSummary]:
    return [
        CheckinSummary.model_validate(checkin)
        for checkin in service.list_submitted(session, user)
    ]


@router.get("/draft")
def get_draft(user: Employee, session: DbSession) -> DraftEnvelope:
    draft = service.get_draft(session, user)
    return DraftEnvelope(draft=DraftResponse.model_validate(draft) if draft else None)


@router.put("/draft")
def save_draft(body: DraftAnswers, user: Employee, session: DbSession) -> DraftResponse:
    draft = service.save_draft(session, user, body, datetime.now(UTC))
    return DraftResponse.model_validate(draft)


@router.post("/draft/submit")
def submit_draft(user: Employee, session: DbSession) -> CheckinDetail:
    checkin = service.submit_draft(session, user, datetime.now(UTC))
    return CheckinDetail.model_validate(checkin)


@router.get("/{checkin_id}")
def get_checkin(
    checkin_id: uuid.UUID, user: Employee, session: DbSession
) -> CheckinDetail:
    return CheckinDetail.model_validate(
        service.get_submitted(session, user, checkin_id)
    )
