from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal

from app.models.rental_status import RentalStatus


class RentalRequestCreate(BaseModel):
    product_id: int
    customer_phone: str

    start_date: datetime
    end_date: datetime

    notes: str | None = None


class RentalRequestUpdateStatus(BaseModel):
    status: RentalStatus

    admin_notes: str | None = None

    quoted_amount: Decimal | None = None

    advance_amount: Decimal | None = None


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