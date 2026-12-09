"""create gyms table

Revision ID: 752e50a0f893
Revises: ce5d04cf390a
Create Date: 2026-12-08 06:24:05.527777

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

# revision identifiers, used by Alembic.
revision: str = "752e50a0f893"
down_revision: Union[str, Sequence[str], None] = "ce5d04cf390a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "gyms",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "uuid",
            UUID(as_uuid=True),
            nullable=False,
            unique=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("location", sa.String(255), nullable=False),
        sa.Column("mobile_number", sa.String(15), nullable=False),
        sa.Column("machine_code", sa.String(50), nullable=False, unique=True),
        sa.Column("machine_token", sa.String(255), nullable=False, unique=True),
        sa.Column(
            "is_suspended",
            sa.Boolean,
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("gyms")