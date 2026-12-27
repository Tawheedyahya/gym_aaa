import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role_id: Mapped[int | None] = mapped_column(
        ForeignKey("roles.id",ondelete="RESTRICT"),
        nullable=True,
        index=True
    )
    role: Mapped[Role | None] = relationship(back_populates="users")

    gym_id: Mapped[int | None] = mapped_column(
        ForeignKey("gyms.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )
    gym: Mapped[Gym | None] = relationship()   # add this

    is_suspended: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

class Gym(Base):
    __tablename__ = "gyms"

    id: Mapped[int] = mapped_column(primary_key=True)

    uuid: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        unique=True,
        nullable=False,
        server_default=func.gen_random_uuid()
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    mobile_number: Mapped[str] = mapped_column(String(15), nullable=False)
    machine_code: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    machine_token: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    parent_gym_id: Mapped[int | None] = mapped_column(
            ForeignKey("gyms.id", ondelete="RESTRICT"),
            nullable=True,
            index=True
        )
    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)
    timezone: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        server_default="Asia/Kolkata",
    )
    is_suspended: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="false"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

class Role(Base):
    __tablename__='roles'
    id: Mapped[int] = mapped_column(primary_key=True)
    uuid: Mapped[uuid.UUID] = mapped_column(
            UUID(as_uuid=True),
            unique=True,
            nullable=False,
            server_default=func.gen_random_uuid()
        )
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    users: Mapped[list[User]] = relationship(back_populates="role")
    created_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now()
        )
