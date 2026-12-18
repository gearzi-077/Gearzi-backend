from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, Dict, Any


class ProductCreate(BaseModel):
    shop_id: int
    category_id: int
    brand_id: int

    name: str = Field(..., min_length=1, max_length=200)

    description: Optional[str] = Field(None, max_length=5000)

    specifications: Optional[Dict[str, Any]] = None

    daily_rate: float = Field(..., gt=0, le=10_000_000)

    deposit_amount: Optional[float] = Field(None, ge=0, le=10_000_000)

    quantity: int = Field(1, ge=0, le=10_000)


class ProductUpdate(BaseModel):
    shop_id: int
    category_id: int
    brand_id: int

    name: str = Field(..., min_length=1, max_length=200)

    description: Optional[str] = Field(None, max_length=5000)

    specifications: Optional[Dict[str, Any]] = None

    daily_rate: float = Field(..., gt=0, le=10_000_000)

    deposit_amount: Optional[float] = Field(None, ge=0, le=10_000_000)

    quantity: int = Field(..., ge=0, le=10_000)

    is_available: bool

    is_active: bool


class ProductResponse(BaseModel):
    id: int

    shop_id: int
    category_id: int
    brand_id: int

    name: str

    description: Optional[str]

    specifications: Optional[Dict[str, Any]]

    daily_rate: float

    deposit_amount: Optional[float]

    quantity: int

    is_available: bool

    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )