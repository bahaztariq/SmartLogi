"""create users table

Revision ID: 3c1f2a9d7e10
Revises: 8b9ab38fba6d
Create Date: 2026-12-26 10:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "3c1f2a9d7e10"
down_revision: Union[str, Sequence[str], None] = "8b9ab38fba6d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=30), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id_livreur", sa.Uuid(), nullable=True),
        sa.Column("id_client_expediteur", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(["id_livreur"], ["livreurs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["id_client_expediteur"], ["clients_expediteurs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id_livreur"),
        sa.UniqueConstraint("id_client_expediteur"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
