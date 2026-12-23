from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    Numeric,
    Float
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.rental_status import RentalStatus


class RentalRequest(Base):
    __tablename__ = "rental_requests"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    customer_phone = Column(
        String(20),
        nullable=False
    )

    start_date = Column(
        DateTime(timezone=True),
        nullable=False
    )

    end_date = Column(
        DateTime(timezone=True),
        nullable=False
    )

    # Where the customer wants the camera — typed area plus optional GPS pin
    customer_location = Column(
        String(300),
        nullable=True
    )

    customer_latitude = Column(
        Float,
        nullable=True
    )

    customer_longitude = Column(
        Float,
        nullable=True
    )

    notes = Column(
        Text,
        nullable=True
    )

    admin_notes = Column(
        Text,
        nullable=True
    )

    status = Column(
        String(20),
        default=RentalStatus.PENDING.value,
        nullable=False
    )

    quoted_amount = Column(
        Numeric(10, 2),
        nullable=True
    )

    advance_amount = Column(
        Numeric(10, 2),
        nullable=True
    )

    approved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user = relationship(
        "User",
        back_populates="rentals"
    )

    product = relationship(
        "Product",
        back_populates="rentals"
    )