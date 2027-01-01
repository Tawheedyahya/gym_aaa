"""create table members

Revision ID: 5c0563af3fcc
Revises: 2664c9db51a2
Create Date: 2026-12-31 09:12:00.827953

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5c0563af3fcc'
down_revision: Union[str, Sequence[str], None] = '2664c9db51a2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "members",  # one row per person
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("uuid", sa.Uuid(), nullable=False, unique=True,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.Integer(),
                  sa.ForeignKey("users.id"), nullable=False, unique=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("mobile_number", sa.String(15), nullable=False, unique=True),
        sa.Column("gender", sa.String(10)),
        sa.Column("date_of_birth", sa.Date()),
        sa.Column("address", sa.String(200)),
        sa.Column("emergency_contact", sa.String(15)),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "gym_members",  # one row per member per gym
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("gym_id", sa.Integer(),
                  sa.ForeignKey("gyms.id"), nullable=False),
        sa.Column("member_id", sa.Integer(),
                  sa.ForeignKey("members.id"), nullable=False),
        sa.Column("joined_on", sa.Date(), nullable=False,
                  server_default=sa.func.current_date()),
        sa.Column("is_suspended", sa.Boolean(), nullable=False,
                  server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("gym_id", "member_id", name="uq_gym_member"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("gym_members")
    op.drop_table("members")