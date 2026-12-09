"""create table products

Revision ID: 3ffaa6d17e20
Revises: d54a40762ad2
Create Date: 2026-12-08 06:46:42.326348

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

# revision identifiers, used by Alembic.
revision: str = "3ffaa6d17e20"
down_revision: Union[str, Sequence[str], None] = "d54a40762ad2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "products",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "uuid",
            UUID(as_uuid=True),
            nullable=False,
            unique=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "gym_id",
            sa.Integer,
            sa.ForeignKey("gyms.id", ondelete="RESTRICT", name="fk_products_gym_id_gyms"),
            nullable=False,
        ),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("code", sa.String(50), nullable=False),
        sa.Column("image", sa.String(255), nullable=True),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "gst_percentage",
            sa.Numeric(5, 2),
            nullable=False,
            server_default="0",
        ),
        sa.CheckConstraint(
            "gst_percentage >= 0 AND gst_percentage <= 100",
            name="ck_products_gst_percentage",
        ),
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
        sa.UniqueConstraint("gym_id", "code", name="uq_products_gym_id_code"),
    )
    op.create_index("ix_products_gym_id", "products", ["gym_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_products_gym_id", table_name="products")
    op.drop_table("products")