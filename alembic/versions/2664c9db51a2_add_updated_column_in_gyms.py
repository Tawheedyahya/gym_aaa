"""add updated column in gyms

Revision ID: 2664c9db51a2
Revises: 28e64537cdca
Create Date: 2026-12-30 09:44:03.264431

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2664c9db51a2'
down_revision: Union[str, Sequence[str], None] = '28e64537cdca'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "gyms",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("gyms", "updated_at")
