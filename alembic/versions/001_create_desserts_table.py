"""create desserts table

Revision ID: 001_create_desserts
Revises:
Create Date: 2026-12-13 23:10:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001_create_desserts"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "desserts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False),
        sa.Column("prep_minutes", sa.Integer(), nullable=False),
        sa.Column("difficulty", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_desserts_id"), "desserts", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_desserts_id"), table_name="desserts")
    op.drop_table("desserts")
