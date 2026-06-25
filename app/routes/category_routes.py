from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.admin_dependencies import require_admin_role

from app.schemas.category_schema import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse
)

from app.services.category_service import CategoryService


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db)
):
    return await CategoryService.create_category(
        db,
        data
    )


@router.get(
    "/",
    response_model=list[CategoryResponse]
)
async def get_categories(
    db: Session = Depends(get_db)
):
    return await CategoryService.get_all_categories(
        db
    )


@router.get(
    "/{category_id}",
    response_model=CategoryResponse
)
async def get_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    return await CategoryService.get_category_by_id(
        db,
        category_id
    )


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    dependencies=[Depends(require_admin_role)]
)
async def update_category(
    category_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db)
):
    return await CategoryService.update_category(
        db,
        category_id,
        data
    )


@router.delete(
    "/{category_id}",
    dependencies=[Depends(require_admin_role)]
)
async def delete_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    return await CategoryService.delete_category(
        db,
        category_id
    )