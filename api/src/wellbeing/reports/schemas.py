import uuid
from typing import Literal

from wellbeing.schemas import ResponseSchema, Score


class TeamOption(ResponseSchema):
    id: uuid.UUID
    name: str


class ReportScope(ResponseSchema):
    type: Literal["organization", "team"]
    name: str


class ReportSummary(ResponseSchema):
    """Aggregates only: never ids, names or answers of individual employees."""

    reporting_month: str
    scope: ReportScope
    eligible_employees: int
    respondents: int
    participation_percent: Score | None
    average_score: Score | None
    average_withheld: bool
