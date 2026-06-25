from pydantic import BaseModel, ConfigDict
from typing import Optional


class ShopCreate(BaseModel):
    name: str
    owner_name: str
    phone: str
    email: Optional[str] = None
    location: str
    notes: Optional[str] = None


class ShopUpdate(BaseModel):
    name: str
    owner_name: str
    phone: str
    email: Optional[str] = None
    location: str
    notes: Optional[str] = None
    is_active: bool = True


class ShopResponse(BaseModel):
    id: int
    name: str
    owner_name: str
    phone: str
    email: Optional[str]
    location: str
    notes: Optional[str]
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )