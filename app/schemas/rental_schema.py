import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from datetime import datetime
from decimal import Decimal

from app.models.rental_status import RentalStatus


class RentalRequestCreate(BaseModel):
    product_id: int
    customer_phone: str

    start_date: datetime
    end_date: datetime

    notes: str | None = Field(None, max_length=1000)

    @field_validator('customer_phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned = re.sub(r'[\s\-()]', '', v)
        if not cleaned.startswith('+'):
            cleaned = f'+91{cleaned}'
        if not re.match(r'^\+[1-9]\d{9,14}$', cleaned):
            raise ValueError("Enter a valid WhatsApp number, e.g. +919876543210")
        return cleaned

    @model_validator(mode='after')
    def check_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("End date must be after the start date")
        if (self.end_date - self.start_date).days > 365:
            raise ValueError("Rental period cannot exceed one year")
        return self


class RentalRequestUpdateStatus(BaseModel):
    status: RentalStatus

    admin_notes: str | None = Field(None, max_length=1000)

    quoted_amount: Decimal | None = Field(None, ge=0, le=10_000_000)

    advance_amount: Decimal | None = Field(None, ge=0, le=10_000_000)


class RentalRequestResponse(BaseModel):
    id: int

    user_id: int
    product_id: int

    customer_phone: str

    start_date: datetime
    end_date: datetime

    notes: str | None = None
    admin_notes: str | None = None

    status: RentalStatus

    quoted_amount: Decimal | None = None
    advance_amount: Decimal | None = None

    approved_at: datetime | None = None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class RentalDetailsResponse(BaseModel):
    rental_id: int

    customer_name: str
    customer_email: str | None = None
    customer_phone: str

    product_name: str
    daily_rate: Decimal
    deposit_amount: Decimal | None = None

    shop_name: str
    shop_location: str
    shop_phone: str

    status: RentalStatus

    start_date: datetime
    end_date: datetime

    notes: str | None = None

    quoted_amount: Decimal | None = None
    advance_amount: Decimal | None = None

    model_config = ConfigDict(
        from_attributes=True
    )