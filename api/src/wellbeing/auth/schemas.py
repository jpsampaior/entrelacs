import uuid
from typing import Annotated

from pydantic import Field

from wellbeing.models import UserRole
from wellbeing.schemas import RequestSchema, ResponseSchema


class LoginRequest(RequestSchema):
    email: Annotated[str, Field(min_length=3, max_length=254)]
    password: Annotated[str, Field(min_length=1, max_length=256)]


class MeResponse(ResponseSchema):
    id: uuid.UUID
    full_name: str
    role: UserRole
    organization_name: str
    team_name: str | None
