"""create users table

Revision ID: ce5d04cf390a
Revises: 
Create Date: 2026-12-08 05:34:36.235597

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

role_enum = sa.Enum("super_admin", "gym_admin", "user",name="user_role")

# revision identifiers, used by Alembic.
revision: str = 'ce5d04cf390a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "users",
        sa.Column("id",sa.Integer,primary_key=True),
        sa.Column("email",sa.String(255),nullable=False,unique=True),
        sa.Column("password",sa.String(255),nullable=False),
        sa.Column("role",role_enum,nullable=False,server_default="gym_admin"),
        sa.Column("is_suspended",sa.Boolean,nullable=False,server_default=sa.false()),
        sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("users")
    role_enum.drop(op.get_bind(), checkfirst=True)
    
