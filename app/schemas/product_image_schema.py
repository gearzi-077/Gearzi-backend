from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ProductImageCreate(BaseModel):
    product_id: int

    image_url: str

    public_id: str | None = None

    is_primary: bool = False


class ProductImageResponse(BaseModel):
    id: int

    product_id: int

    image_url: str

    public_id: str | None = None

    is_primary: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )