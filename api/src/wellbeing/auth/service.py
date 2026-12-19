import uuid
from datetime import datetime, timedelta
from functools import cache

import jwt
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from wellbeing.auth.schemas import MeResponse
from wellbeing.config import Settings
from wellbeing.errors import InvalidCredentialsError, UnauthenticatedError
from wellbeing.models import Organization, Team, User

ALGORITHM = "HS256"
_hasher = PasswordHash.recommended()


@cache
def _dummy_hash() -> str:
    return _hasher.hash(uuid.uuid4().hex)


def authenticate(session: Session, email: str, password: str) -> User:
    user = session.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None:
        # Verify anyway so unknown emails take as long as wrong passwords.
        _hasher.verify(password, _dummy_hash())
        raise InvalidCredentialsError
    if not _hasher.verify(password, user.password_hash):
        raise InvalidCredentialsError
    return user


def create_token(user_id: uuid.UUID, settings: Settings, now: datetime) -> str:
    claims = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=settings.session_hours),
    }
    # PyJWT types `key` with optional `cryptography` classes, unknown without it.
    return jwt.encode(  # pyright: ignore[reportUnknownMemberType]
        claims, settings.jwt_secret.get_secret_value(), ALGORITHM
    )


def user_from_token(session: Session, token: str, settings: Settings) -> User:
    try:
        claims = jwt.decode(  # pyright: ignore[reportUnknownMemberType]
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "iat", "exp"]},
        )
        user_id = uuid.UUID(str(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError) as error:
        raise UnauthenticatedError from error
    user = session.get(User, user_id)
    if user is None:
        raise UnauthenticatedError
    return user


def describe(session: Session, user: User) -> MeResponse:
    organization = session.get_one(Organization, user.organization_id)
    team = session.get(Team, user.team_id) if user.team_id else None
    return MeResponse(
        id=user.id,
        full_name=user.full_name,
        role=user.role,
        organization_name=organization.name,
        team_name=team.name if team else None,
    )
