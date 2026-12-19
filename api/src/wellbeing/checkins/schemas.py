import uuid
from datetime import datetime
from typing import Annotated

from pydantic import Field

from wellbeing.schemas import RequestSchema, ResponseSchema, Score

Answer = Annotated[int, Field(ge=0, le=10)]


class DraftAnswers(RequestSchema):
    """The full draft state: every answer is sent, null when unanswered."""

    connected: Answer | None
    supported: Answer | None
    workload: Answer | None


class DraftResponse(ResponseSchema):
    id: uuid.UUID
    connected: int | None
    supported: int | None
    workload: int | None
    updated_at: datetime


class DraftEnvelope(ResponseSchema):
    draft: DraftResponse | None


class CheckinSummary(ResponseSchema):
    id: uuid.UUID
    submitted_at: datetime
    score: Score


class CheckinDetail(ResponseSchema):
    id: uuid.UUID
    connected: int
    supported: int
    workload: int
    score: Score
    submitted_at: datetime
