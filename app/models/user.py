from sqlalchemy import Column, Integer, String, DateTime, Boolean, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(255),
        unique=True,
        nullable=True,
        index=True
    )

    phone = Column(
        String(20),
        unique=True,
        nullable=True,
        index=True
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(20),
        default="customer",
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    rentals = relationship(
        "RentalRequest",
        back_populates="user"
    )

    __table_args__ = (
        UniqueConstraint(
            "email",
            name="uq_users_email"
        ),
        UniqueConstraint(
            "phone",
            name="uq_users_phone"
        ),
    )