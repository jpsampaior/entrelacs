from typing import Annotated

from fastapi import Cookie, Depends, Request

from wellbeing.auth.service import user_from_token
from wellbeing.config import Settings
from wellbeing.db import DbSession
from wellbeing.errors import ForbiddenError, UnauthenticatedError
from wellbeing.models import User, UserRole

SESSION_COOKIE = "session"


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


AppSettings = Annotated[Settings, Depends(get_settings)]


def current_user(
    session: DbSession,
    settings: AppSettings,
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> User:
    # Role, organization and team always come from this row, never the token.
    if token is None:
        raise UnauthenticatedError
    return user_from_token(session, token, settings)


CurrentUser = Annotated[User, Depends(current_user)]


def require_employee(user: CurrentUser) -> User:
    if user.role != UserRole.EMPLOYEE:
        raise ForbiddenError
    return user


def require_hr(user: CurrentUser) -> User:
    if user.role != UserRole.HR:
        raise ForbiddenError
    return user


Employee = Annotated[User, Depends(require_employee)]
HrUser = Annotated[User, Depends(require_hr)]
