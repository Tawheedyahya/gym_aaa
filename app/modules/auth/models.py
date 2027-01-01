
# import uuid
# from datetime import datetime

# from sqlalchemy import (
#     Boolean,
#     DateTime,
#     Float,
#     ForeignKey,
#     String,
#     func,
# )
# from sqlalchemy.dialects.postgresql import UUID
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.core.database import Base


# class User(Base):
#     __tablename__ = "users"

#     id: Mapped[int] = mapped_column(primary_key=True)

#     email: Mapped[str] = mapped_column(
#         String(255),
#         unique=True,
#         nullable=False,
#     )

#     password: Mapped[str] = mapped_column(
#         String(255),
#         nullable=False,
#     )

#     # User -> Role (many users belong to one role)
#     role_id: Mapped[int | None] = mapped_column(
#         ForeignKey("roles.id", ondelete="RESTRICT"),
#         nullable=True,
#         index=True,
#     )

#     role: Mapped["Role | None"] = relationship(
#         back_populates="users",
#     )

#     # User -> Gym (many users belong to one gym)
#     gym_id: Mapped[int | None] = mapped_column(
#         ForeignKey("gyms.id", ondelete="RESTRICT"),
#         nullable=True,
#         index=True,
#     )

#     gym: Mapped["Gym | None"] = relationship(
#         back_populates="users",
#     )

#     is_suspended: Mapped[bool] = mapped_column(
#         Boolean,
#         nullable=False,
#         default=False,
#         server_default="false",
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         nullable=False,
#         server_default=func.now(),
#     )


# class Gym(Base):
#     __tablename__ = "gyms"

#     id: Mapped[int] = mapped_column(primary_key=True)

#     uuid: Mapped[uuid.UUID] = mapped_column(
#         UUID(as_uuid=True),
#         unique=True,
#         nullable=False,
#         server_default=func.gen_random_uuid(),
#     )

#     name: Mapped[str] = mapped_column(
#         String(150),
#         nullable=False,
#     )

#     address: Mapped[str] = mapped_column(
#         String(255),
#         nullable=False,
#     )

#     mobile_number: Mapped[str] = mapped_column(
#         String(15),
#         nullable=False,
#     )

#     machine_code: Mapped[str | None] = mapped_column(
#         String(50),
#         unique=True,
#         nullable=True,
#     )

#     machine_token: Mapped[str | None] = mapped_column(
#         String(255),
#         unique=True,
#         nullable=True,
#     )

#     # Self-referencing foreign key
#     parent_gym_id: Mapped[int | None] = mapped_column(
#         ForeignKey("gyms.id", ondelete="RESTRICT"),
#         nullable=True,
#         index=True,
#     )

#     # Parent gym -> Child gyms
#     parent_gym: Mapped["Gym | None"] = relationship(
#         "Gym",
#         back_populates="child_gyms",
#         remote_side="Gym.id",
#     )

#     child_gyms: Mapped[list["Gym"]] = relationship(
#         "Gym",
#         back_populates="parent_gym",
#     )

#     # Gym -> Users
#     users: Mapped[list["User"]] = relationship(
#         back_populates="gym",
#     )

#     latitude: Mapped[float | None] = mapped_column(
#         Float,
#         nullable=True,
#     )

#     longitude: Mapped[float | None] = mapped_column(
#         Float,
#         nullable=True,
#     )

#     timezone: Mapped[str] = mapped_column(
#         String(50),
#         nullable=False,
#         server_default="Asia/Kolkata",
#     )

#     is_suspended: Mapped[bool] = mapped_column(
#         Boolean,
#         nullable=False,
#         default=False,
#         server_default="false",
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         nullable=False,
#         server_default=func.now(),
#     )

#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         nullable=False,
#         server_default=func.now(),
#         onupdate=func.now()
#     )


# class Role(Base):
#     __tablename__ = "roles"

#     id: Mapped[int] = mapped_column(primary_key=True)

#     uuid: Mapped[uuid.UUID] = mapped_column(
#         UUID(as_uuid=True),
#         unique=True,
#         nullable=False,
#         server_default=func.gen_random_uuid(),
#     )

#     name: Mapped[str] = mapped_column(
#         String(100),
#         unique=True,
#         nullable=False,
#     )

#     # Role -> Users
#     users: Mapped[list["User"]] = relationship(
#         back_populates="role",
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         nullable=False,
#         server_default=func.now(),
#     )
