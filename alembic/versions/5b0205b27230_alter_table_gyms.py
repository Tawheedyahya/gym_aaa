"""Alter table gyms

Revision ID: 5b0205b27230
Revises: d54a40762ad2
Create Date: 2026-12-25 15:44:36.693867

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b0205b27230'
down_revision: Union[str, Sequence[str], None] = 'd54a40762ad2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('gyms', sa.Column('parent_gym_id', sa.Integer, nullable=True))
    op.add_column('gyms',sa.Column('latitude', sa.Float, nullable=True))
    op.add_column('gyms', sa.Column('longitude', sa.Float, nullable=True))

    op.create_foreign_key(
        'fk_gyms_parent_gym_id',  # constraint name
        'gyms',                   # source table
        'gyms',                   # referenced table
        ['parent_gym_id'],        # local column
        ['id'],                   # referenced column
    )
    op.alter_column('gyms', 'location', new_column_name='address')


def downgrade() -> None:
    op.drop_constraint('fk_gyms_parent_gym_id', 'gyms', type_='foreignkey')
    op.drop_column('gyms', 'parent_gym_id')
    op.drop_column('gyms', 'latitude')
    op.drop_column('gyms', 'longitude')
    op.alter_column('gyms', 'address', new_column_name='location')
