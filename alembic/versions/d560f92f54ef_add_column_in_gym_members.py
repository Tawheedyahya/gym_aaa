"""add column in gym_members

Revision ID: d560f92f54ef
Revises: 5c0563af3fcc
Create Date: 2027-01-02 06:16:36.911479

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd560f92f54ef'
down_revision: Union[str, Sequence[str], None] = '5c0563af3fcc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'gym_members',
        sa.Column(
            'uuid',
            sa.Uuid(),
            nullable=False,
            server_default=sa.text('gen_random_uuid()')
        )
    )


def downgrade() -> None:
    op.drop_column('gym_members','uuid')
