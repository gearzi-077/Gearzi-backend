from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.admin_dependencies import require_admin_role

from app.schemas.shop_schema import (
    ShopCreate,
    ShopUpdate,
    ShopResponse
)

from app.services.shop_service import ShopService


router = APIRouter(
    prefix="/shops",
    tags=["Shops"]
)


@router.post(
    "/",
    response_model=ShopResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def create_shop(
    data: ShopCreate,
    db: Session = Depends(get_db)
):
    return await ShopService.create_shop(
        db,
        data
    )


@router.get(
    "/",
    response_model=list[ShopResponse]
)
async def get_shops(
    db: Session = Depends(get_db)
):
    return await ShopService.get_all_shops(
        db
    )


@router.get(
    "/{shop_id}",
    response_model=ShopResponse
)
async def get_shop(
    shop_id: int,
    db: Session = Depends(get_db)
):
    return await ShopService.get_shop_by_id(
        db,
        shop_id
    )


@router.put(
    "/{shop_id}",
    response_model=ShopResponse,
    dependencies=[Depends(require_admin_role)]
)
async def update_shop(
    shop_id: int,
    data: ShopUpdate,
    db: Session = Depends(get_db)
):
    return await ShopService.update_shop(
        db,
        shop_id,
        data
    )


@router.delete(
    "/{shop_id}",
    dependencies=[Depends(require_admin_role)]
)
async def delete_shop(
    shop_id: int,
    db: Session = Depends(get_db)
):
    return await ShopService.delete_shop(
        db,
        shop_id
    )