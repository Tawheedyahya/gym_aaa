"""alter table gyms

Revision ID: 45a952e32a88
Revises: 9ccdd6b7a0bf
Create Date: 2026-12-09 10:21:40.842899

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '45a952e32a88'
down_revision: Union[str, Sequence[str], None] = '9ccdd6b7a0bf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "gyms",
        sa.Column(
            "timezone",
            sa.String(50),
            nullable=False,
            server_default="Asia/Kolkata"
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("gyms","timezone")