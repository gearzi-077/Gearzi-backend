from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.admin_dependencies import (
    require_admin_role
)

from app.schemas.product_schema import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

from app.services.product_service import (
    ProductService
)

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db)
):
    return await ProductService.create_product(
        db,
        data
    )


@router.get(
    "/",
    response_model=list[ProductResponse]
)
async def get_products(
    db: Session = Depends(get_db)
):
    return await ProductService.get_all_products(
        db
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
async def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return await ProductService.get_product_by_id(
        db,
        product_id
    )


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    dependencies=[Depends(require_admin_role)]
)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db)
):
    return await ProductService.update_product(
        db,
        product_id,
        data
    )


@router.delete(
    "/{product_id}",
    dependencies=[Depends(require_admin_role)]
)
async def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return await ProductService.delete_product(
        db,
        product_id
    )