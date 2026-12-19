"""Demo data. Fictional organizations and people; local use only."""

import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from pwdlib import PasswordHash
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import text
from sqlalchemy.orm import Session

from wellbeing.checkins.scoring import compute_score
from wellbeing.config import load_settings
from wellbeing.db import create_db_engine, create_session_factory
from wellbeing.models import (
    Checkin,
    CheckinStatus,
    Organization,
    Team,
    User,
    UserRole,
)

logger = logging.getLogger(__name__)


class SeedSettings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True, extra="ignore")

    demo_password: SecretStr


@dataclass(frozen=True)
class TeamSeed:
    name: str
    employees: int
    submitted: int = 0
    # Of the submitters, how many submitted twice in the month.
    repeat: int = 0
    # Of the remaining employees, how many hold an open draft.
    drafts: int = 0
    # Of the remaining employees, how many submitted only in the previous month.
    previous_month: int = 0


ORGANIZATIONS: dict[tuple[str, str], list[TeamSeed]] = {
    ("Acme Logistics", "acme.test"): [
        TeamSeed("Engineering", employees=8, submitted=6, repeat=1),
        TeamSeed("Sales", employees=5, submitted=3),
        TeamSeed("Support", employees=4, drafts=2),
        TeamSeed("Legal", employees=0),
    ],
    ("Globex Studio", "globex.test"): [
        TeamSeed("Design", employees=7, submitted=5),
        TeamSeed("Operations", employees=6, submitted=4, previous_month=1),
        TeamSeed("Finance", employees=3),
    ],
}

FIRST_NAMES = [
    "Ada", "Bruno", "Clara", "Diego", "Elena", "Felix", "Gina", "Hugo", "Iris",
    "Jonas", "Kira", "Leo", "Mara", "Nico", "Olga", "Pablo", "Quinn", "Rosa",
    "Sami", "Tara", "Udo", "Vera", "Wes", "Xena", "Yara", "Zeno", "Alba",
    "Boris", "Cora", "Dario", "Edda", "Fabio", "Greta", "Henri", "Ines",
]  # fmt: skip
LAST_NAMES = [
    "Almeida", "Brandt", "Costa", "Dahl", "Esposito", "Fischer", "Garcia",
    "Holm", "Ito", "Jensen", "Klein", "Lopez", "Moreau", "Novak", "Okafor",
    "Petrov", "Quist", "Rossi", "Silva", "Tanaka", "Ueda", "Vidal", "Weber",
    "Xavier", "Young", "Zimmer", "Abreu", "Berg", "Castro", "Duarte", "Eklund",
    "Ferraz", "Gomez", "Haas", "Ivanova",
]  # fmt: skip


def month_start(reporting_month: str) -> datetime:
    year, month = (int(part) for part in reporting_month.split("-"))
    return datetime(year, month, 1, tzinfo=UTC)


def _answers(person: int, submission: int) -> tuple[int, int, int]:
    return (
        (person * 3 + submission) % 7 + 3,
        (person * 5 + submission) % 6 + 4,
        (person * 2 + submission) % 8 + 2,
    )


def _submitted(user: User, answers: tuple[int, int, int], at: datetime) -> Checkin:
    connected, supported, workload = answers
    return Checkin(
        user_id=user.id,
        status=CheckinStatus.SUBMITTED,
        connected=connected,
        supported=supported,
        workload=workload,
        score=compute_score(*answers),
        created_at=at,
        updated_at=at,
        submitted_at=at,
    )


def seed(
    session: Session, password_hash: str, reporting_month: str, now: datetime
) -> None:
    session.execute(text("TRUNCATE checkins, users, teams, organizations"))
    start = month_start(reporting_month)
    person = 0

    def in_month(day: int, hour: int = 9) -> datetime:
        # Seeded submissions are never dated after the seed run.
        return min(start + timedelta(days=day - 1, hours=hour), now)

    for (org_name, domain), teams in ORGANIZATIONS.items():
        organization = Organization(name=org_name)
        session.add(organization)
        session.flush()
        session.add(
            User(
                email=f"hr@{domain}",
                password_hash=password_hash,
                full_name=f"{org_name} HR",
                role=UserRole.HR,
                organization_id=organization.id,
            )
        )

        for team_seed in teams:
            team = Team(organization_id=organization.id, name=team_seed.name)
            session.add(team)
            session.flush()

            for index in range(team_seed.employees):
                first, last = FIRST_NAMES[person], LAST_NAMES[person]
                user = User(
                    email=f"{first}.{last}@{domain}".lower(),
                    password_hash=password_hash,
                    full_name=f"{first} {last}",
                    role=UserRole.EMPLOYEE,
                    organization_id=organization.id,
                    team_id=team.id,
                )
                session.add(user)
                session.flush()

                day = 1 + person % 14
                others = index - team_seed.submitted
                if index < team_seed.submitted:
                    session.add(_submitted(user, _answers(person, 0), in_month(day)))
                    if index < team_seed.repeat:
                        later = in_month(day + 2, hour=15)
                        session.add(_submitted(user, _answers(person, 1), later))
                elif others < team_seed.drafts:
                    session.add(
                        Checkin(
                            user_id=user.id,
                            status=CheckinStatus.DRAFT,
                            connected=_answers(person, 0)[0],
                        )
                    )
                elif others < team_seed.drafts + team_seed.previous_month:
                    before = start - timedelta(days=10)
                    session.add(_submitted(user, _answers(person, 0), before))
                person += 1

    session.flush()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    seed_settings = SeedSettings()  # pyright: ignore[reportCallIssue]
    password_hash = PasswordHash.recommended().hash(
        seed_settings.demo_password.get_secret_value()
    )
    engine = create_db_engine(settings.database_url)
    with create_session_factory(engine)() as session:
        seed(session, password_hash, settings.reporting_month, datetime.now(UTC))
        session.commit()
    engine.dispose()
    logger.info("Seeded demo data for %s", settings.reporting_month)


if __name__ == "__main__":
    main()
