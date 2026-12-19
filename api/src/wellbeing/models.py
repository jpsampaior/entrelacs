import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    MetaData,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class UserRole(StrEnum):
    EMPLOYEE = "employee"
    HR = "hr"


class CheckinStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


def _enum_values(enum: type[StrEnum]) -> list[str]:
    return [member.value for member in enum]


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    name: Mapped[str] = mapped_column(Text, unique=True)


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("organization_id", "name"),
        # Target of the users composite FK: a user's team is in the user's org.
        UniqueConstraint("id", "organization_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
    name: Mapped[str] = mapped_column(Text)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("(role = 'employee') = (team_id IS NOT NULL)", "team_by_role"),
        CheckConstraint("email = lower(email)", "email_lowercase"),
        ForeignKeyConstraint(
            ["team_id", "organization_id"], ["teams.id", "teams.organization_id"]
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(Text)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", values_callable=_enum_values)
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
    team_id: Mapped[uuid.UUID | None]


class Checkin(Base):
    __tablename__ = "checkins"
    __table_args__ = (
        CheckConstraint("connected BETWEEN 0 AND 10", "connected_range"),
        CheckConstraint("supported BETWEEN 0 AND 10", "supported_range"),
        CheckConstraint("workload BETWEEN 0 AND 10", "workload_range"),
        CheckConstraint(
            "status = 'draft' AND score IS NULL AND submitted_at IS NULL"
            " OR status = 'submitted' AND connected IS NOT NULL"
            " AND supported IS NOT NULL AND workload IS NOT NULL"
            " AND score IS NOT NULL AND submitted_at IS NOT NULL",
            "status_complete",
        ),
        Index(
            "uq_checkins_one_draft_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'draft'"),
        ),
        Index(None, "status", "submitted_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    status: Mapped[CheckinStatus] = mapped_column(
        Enum(CheckinStatus, name="checkin_status", values_callable=_enum_values)
    )
    connected: Mapped[int | None] = mapped_column(SmallInteger)
    supported: Mapped[int | None] = mapped_column(SmallInteger)
    workload: Mapped[int | None] = mapped_column(SmallInteger)
    score: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
