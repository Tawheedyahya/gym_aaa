# from sqlalchemy import (
#     Boolean,
#     ForeignKey,
#     Integer,
#     String,
#     Text,
#     UniqueConstraint,
#     false,
# )
# from sqlalchemy.orm import Mapped, mapped_column

# from app.core.database import Base


# class GymPaymentConfig(Base):
#     __tablename__ = "gym_payment_configs"
#     __table_args__ = (
#         UniqueConstraint("gym_id", "provider", name="uq_gym_payment_configs_gym_provider"),
#     )

#     id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
#     gym_id: Mapped[int] = mapped_column(
#         ForeignKey("gyms.id", ondelete="CASCADE"), nullable=False
#     )
#     provider: Mapped[str] = mapped_column(String(20), nullable=False)
#     currency: Mapped[str] = mapped_column(String(3), nullable=False)
#     key_id: Mapped[str] = mapped_column(String(100), nullable=False)
#     key_secret_enc: Mapped[str] = mapped_column(Text, nullable=False)
#     webhook_secret_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
#     is_verified: Mapped[bool] = mapped_column(
#         Boolean, nullable=False, default=False, server_default=false()
#     )