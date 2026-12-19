from datetime import UTC, datetime

from fastapi import APIRouter, Response, status

from wellbeing.auth import service
from wellbeing.auth.deps import SESSION_COOKIE, AppSettings, CurrentUser
from wellbeing.auth.schemas import LoginRequest, MeResponse
from wellbeing.db import DbSession

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(
    body: LoginRequest, response: Response, session: DbSession, settings: AppSettings
) -> MeResponse:
    user = service.authenticate(session, body.email, body.password)
    response.set_cookie(
        SESSION_COOKIE,
        service.create_token(user.id, settings, datetime.now(UTC)),
        max_age=settings.session_hours * 3600,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )
    return service.describe(session, user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, settings: AppSettings) -> None:
    response.delete_cookie(
        SESSION_COOKIE,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


@router.get("/me")
def me(user: CurrentUser, session: DbSession) -> MeResponse:
    return service.describe(session, user)
