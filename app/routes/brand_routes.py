from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.admin_dependencies import require_admin_role

from app.schemas.brand_schema import (
    BrandCreate,
    BrandUpdate,
    BrandResponse
)

from app.services.brand_service import BrandService


router = APIRouter(
    prefix="/brands",
    tags=["Brands"]
)


@router.post(
    "/",
    response_model=BrandResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def create_brand(
    data: BrandCreate,
    db: Session = Depends(get_db)
):
    return await BrandService.create_brand(
        db,
        data
    )


@router.get(
    "/",
    response_model=list[BrandResponse]
)
async def get_brands(
    db: Session = Depends(get_db)
):
    return await BrandService.get_all_brands(
        db
    )


@router.get(
    "/{brand_id}",
    response_model=BrandResponse
)
async def get_brand(
    brand_id: int,
    db: Session = Depends(get_db)
):
    return await BrandService.get_brand_by_id(
        db,
        brand_id
    )


@router.put(
    "/{brand_id}",
    response_model=BrandResponse,
    dependencies=[Depends(require_admin_role)]
)
async def update_brand(
    brand_id: int,
    data: BrandUpdate,
    db: Session = Depends(get_db)
):
    return await BrandService.update_brand(
        db,
        brand_id,
        data
    )


@router.delete(
    "/{brand_id}",
    dependencies=[Depends(require_admin_role)]
)
async def delete_brand(
    brand_id: int,
    db: Session = Depends(get_db)
):
    return await BrandService.delete_brand(
        db,
        brand_id
    )