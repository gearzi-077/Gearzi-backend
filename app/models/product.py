from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    ForeignKey,
    Numeric,
    Text,
    JSON
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)

    shop_id = Column(
        Integer,
        ForeignKey("shops.id"),
        nullable=False
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False
    )

    brand_id = Column(
        Integer,
        ForeignKey("brands.id"),
        nullable=False
    )

    name = Column(
        String(255),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    specifications = Column(
        JSON,
        nullable=True
    )

    daily_rate = Column(
        Numeric(10, 2),
        nullable=False
    )

    deposit_amount = Column(
        Numeric(10, 2),
        nullable=True
    )

    quantity = Column(
        Integer,
        default=1
    )

    is_available = Column(
        Boolean,
        default=True
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    shop = relationship(
        "Shop",
        back_populates="products"
    )

    rentals = relationship(
        "RentalRequest",
        back_populates="product"
    )

    images = relationship(
        "ProductImage",
        back_populates="product",
        cascade="all, delete-orphan"
    )