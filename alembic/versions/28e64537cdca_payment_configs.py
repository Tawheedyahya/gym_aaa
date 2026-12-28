"""payment configs

Revision ID: 28e64537cdca
Revises: 5b0205b27230
Create Date: 2026-12-28 06:33:22.630886

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '28e64537cdca'
down_revision: Union[str, Sequence[str], None] = '5b0205b27230'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "gym_payment_configs",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "gym_id",
            sa.Integer,
            sa.ForeignKey("gyms.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(20), nullable=True),   # razorpay, curlec, hitpay
        sa.Column("currency", sa.String(3), nullable=True),    # INR, MYR, SGD
        sa.Column("key_id", sa.String(100), nullable=True),
        sa.Column("key_secret_enc", sa.Text, nullable=True),
        sa.Column("webhook_secret_enc", sa.Text, nullable=True),
        sa.Column("is_verified",sa.Boolean,default=sa.false()),
        sa.UniqueConstraint("gym_id", name="uq_gym_payment_configs_gym_id"),
    )


def downgrade() -> None:
    op.drop_table("gym_payment_configs")