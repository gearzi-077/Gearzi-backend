from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any


class ProductCreate(BaseModel):
    shop_id: int
    category_id: int
    brand_id: int

    name: str

    description: Optional[str] = None

    specifications: Optional[Dict[str, Any]] = None

    daily_rate: float

    deposit_amount: Optional[float] = None

    quantity: int = 1


class ProductUpdate(BaseModel):
    shop_id: int
    category_id: int
    brand_id: int

    name: str

    description: Optional[str] = None

    specifications: Optional[Dict[str, Any]] = None

    daily_rate: float

    deposit_amount: Optional[float] = None

    quantity: int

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