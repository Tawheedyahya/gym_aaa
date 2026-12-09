"""create table orders

Revision ID: 9ccdd6b7a0bf
Revises: 3ffaa6d17e20
Create Date: 2026-12-08 06:59:44.753533

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

# revision identifiers, used by Alembic.
revision: str = "9ccdd6b7a0bf"
down_revision: Union[str, Sequence[str], None] = "3ffaa6d17e20"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

payment_status_enum = sa.Enum(
    "pending", "paid", "failed", "refunded", name="payment_status"
)


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "orders",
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
            sa.ForeignKey("gyms.id", ondelete="RESTRICT", name="fk_orders_gym_id_gyms"),
            nullable=False,
        ),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "paid_status",
            payment_status_enum,
            nullable=False,
            server_default="pending",
        ),
        sa.Column("razorpay_order_id", sa.String(64), nullable=True, unique=True),
        sa.Column("razorpay_payment_id", sa.String(64), nullable=True),
        sa.Column("razorpay_response", JSONB, nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_orders_gym_id", "orders", ["gym_id"])

    op.create_table(
        "order_items",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "order_id",
            sa.Integer,
            sa.ForeignKey(
                "orders.id",
                ondelete="CASCADE",
                name="fk_order_items_order_id_orders",
            ),
            nullable=False,
        ),
        sa.Column(
            "product_id",
            sa.Integer,
            sa.ForeignKey(
                "products.id",
                ondelete="RESTRICT",
                name="fk_order_items_product_id_products",
            ),
            nullable=False,
        ),
        sa.Column("quantity", sa.Integer, nullable=False, server_default="1"),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "gst_percentage", sa.Numeric(5, 2), nullable=False, server_default="0"
        ),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_order_items_quantity"),
    )
    op.create_index("ix_order_items_order_id", "order_items", ["order_id"])
    op.create_index("ix_order_items_product_id", "order_items", ["product_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_order_items_product_id", table_name="order_items")
    op.drop_index("ix_order_items_order_id", table_name="order_items")
    op.drop_table("order_items")
    op.drop_index("ix_orders_gym_id", table_name="orders")
    op.drop_table("orders")
    payment_status_enum.drop(op.get_bind(), checkfirst=True)