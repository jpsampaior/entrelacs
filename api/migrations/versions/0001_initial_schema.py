"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

user_role = sa.Enum("employee", "hr", name="user_role")
checkin_status = sa.Enum("draft", "submitted", name="checkin_status")


def upgrade() -> None:
    op.create_table(
        "organizations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_organizations"),
        sa.UniqueConstraint("name", name="uq_organizations_name"),
    )
    op.create_table(
        "teams",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_teams"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_teams_organization_id_organizations",
        ),
        sa.UniqueConstraint(
            "organization_id", "name", name="uq_teams_organization_id_name"
        ),
        sa.UniqueConstraint(
            "id", "organization_id", name="uq_teams_id_organization_id"
        ),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("full_name", sa.Text(), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("team_id", sa.Uuid(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name="fk_users_organization_id_organizations",
        ),
        sa.ForeignKeyConstraint(
            ["team_id", "organization_id"],
            ["teams.id", "teams.organization_id"],
            name="fk_users_team_id_organization_id_teams",
        ),
        sa.CheckConstraint(
            "(role = 'employee') = (team_id IS NOT NULL)", name="ck_users_team_by_role"
        ),
        sa.CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
    )
    op.create_table(
        "checkins",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("status", checkin_status, nullable=False),
        sa.Column("connected", sa.SmallInteger(), nullable=True),
        sa.Column("supported", sa.SmallInteger(), nullable=True),
        sa.Column("workload", sa.SmallInteger(), nullable=True),
        sa.Column("score", sa.Numeric(4, 1), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_checkins"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_checkins_user_id_users"
        ),
        sa.CheckConstraint(
            "connected BETWEEN 0 AND 10", name="ck_checkins_connected_range"
        ),
        sa.CheckConstraint(
            "supported BETWEEN 0 AND 10", name="ck_checkins_supported_range"
        ),
        sa.CheckConstraint(
            "workload BETWEEN 0 AND 10", name="ck_checkins_workload_range"
        ),
        sa.CheckConstraint(
            "status = 'draft' AND score IS NULL AND submitted_at IS NULL"
            " OR status = 'submitted' AND connected IS NOT NULL"
            " AND supported IS NOT NULL AND workload IS NOT NULL"
            " AND score IS NOT NULL AND submitted_at IS NOT NULL",
            name="ck_checkins_status_complete",
        ),
    )
    op.create_index(
        "uq_checkins_one_draft_per_user",
        "checkins",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("status = 'draft'"),
    )
    op.create_index(
        "ix_checkins_status_submitted_at", "checkins", ["status", "submitted_at"]
    )


def downgrade() -> None:
    op.drop_table("checkins")
    op.drop_table("users")
    op.drop_table("teams")
    op.drop_table("organizations")
    checkin_status.drop(op.get_bind())
    user_role.drop(op.get_bind())
