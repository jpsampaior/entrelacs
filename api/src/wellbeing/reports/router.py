import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from wellbeing.auth.deps import AppSettings, HrUser, require_hr
from wellbeing.db import DbSession
from wellbeing.reports import service
from wellbeing.reports.schemas import ReportScope, ReportSummary, TeamOption

router = APIRouter(
    prefix="/api/reports",
    tags=["reports"],
    dependencies=[Depends(require_hr)],
)


@router.get("/teams")
def list_teams(user: HrUser, session: DbSession) -> list[TeamOption]:
    return [
        TeamOption.model_validate(team) for team in service.list_teams(session, user)
    ]


@router.get("/summary")
def get_summary(
    user: HrUser,
    session: DbSession,
    settings: AppSettings,
    team_id: Annotated[uuid.UUID | None, Query(alias="teamId")] = None,
) -> ReportSummary:
    team = service.get_team(session, user, team_id) if team_id else None
    if team:
        scope = ReportScope(type="team", name=team.name)
    else:
        scope = ReportScope(
            type="organization", name=service.organization_name(session, user)
        )
    result = service.summarize(session, user, team, settings.reporting_month)
    return ReportSummary(
        reporting_month=settings.reporting_month,
        scope=scope,
        eligible_employees=result.eligible_employees,
        respondents=result.respondents,
        participation_percent=result.participation_percent,
        average_score=result.average_score,
        average_withheld=result.average_withheld,
    )
