"""alter table users add gym_id

Revision ID: d54a40762ad2
Revises: 752e50a0f893
Create Date: 2026-12-08 06:34:20.932309

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd54a40762ad2'
down_revision: Union[str, Sequence[str], None] = '752e50a0f893'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("users",sa.Column("gym_id",sa.Integer,nullable=True))
    op.create_foreign_key(
        "fk_users_gym_id_gyms",
        "users",
        "gyms",
        ["gym_id"],
        ["id"],
        ondelete="RESTRICT"
    )
    op.create_index("ix_users_gym_id","users",["gym_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_users_gym_id", table_name="users")
    op.drop_constraint("fk_users_gym_id_gyms", "users", type_="foreignkey")
    op.drop_column("users", "gym_id")
