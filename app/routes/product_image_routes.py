from fastapi import (
    APIRouter,
    Depends,
    status
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.admin_dependencies import (
    require_admin_role
)

from app.schemas.product_image_schema import (
    ProductImageCreate,
    ProductImageResponse
)

from app.services.product_image_service import (
    ProductImageService
)

router = APIRouter(
    prefix="/product-images",
    tags=["Product Images"]
)


@router.post(
    "/",
    response_model=ProductImageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def create_product_image(
    data: ProductImageCreate,
    db: Session = Depends(get_db)
):
    return await ProductImageService.create_image(
        db,
        data
    )


@router.get(
    "/product/{product_id}",
    response_model=list[ProductImageResponse]
)
async def get_product_images(
    product_id: int,
    db: Session = Depends(get_db)
):
    return await ProductImageService.get_product_images(
        db,
        product_id
    )


@router.delete(
    "/{image_id}",
    dependencies=[Depends(require_admin_role)]
)
async def delete_product_image(
    image_id: int,
    db: Session = Depends(get_db)
):
    return await ProductImageService.delete_image(
        db,
        image_id
    )