from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.category_repository import CategoryRepository


class CategoryService:

    @staticmethod
    async def create_category(
        db: Session,
        data
    ):
        existing = CategoryRepository.get_by_name(
            db,
            data.name
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category already exists"
            )

        return CategoryRepository.create(
            db,
            data.name
        )

    @staticmethod
    async def get_all_categories(
        db: Session
    ):
        return CategoryRepository.get_all(db)

    @staticmethod
    async def get_category_by_id(
        db: Session,
        category_id: int
    ):
        category = CategoryRepository.get_by_id(
            db,
            category_id
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

        return category

    @staticmethod
    async def update_category(
        db: Session,
        category_id: int,
        data
    ):
        category = CategoryRepository.get_by_id(
            db,
            category_id
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

        return CategoryRepository.update(
            db,
            category,
            data.name
        )

    @staticmethod
    async def delete_category(
        db: Session,
        category_id: int
    ):
        category = CategoryRepository.get_by_id(
            db,
            category_id
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

        CategoryRepository.delete(
            db,
            category
        )

        return {
            "message": "Category deleted successfully"
        }