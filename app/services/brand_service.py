from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.brand_repository import BrandRepository


class BrandService:

    @staticmethod
    async def create_brand(
        db: Session,
        data
    ):
        existing = BrandRepository.get_by_name(
            db,
            data.name
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Brand already exists"
            )

        return BrandRepository.create(
            db,
            data.name
        )

    @staticmethod
    async def get_all_brands(
        db: Session
    ):
        return BrandRepository.get_all(db)

    @staticmethod
    async def get_brand_by_id(
        db: Session,
        brand_id: int
    ):
        brand = BrandRepository.get_by_id(
            db,
            brand_id
        )

        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found"
            )

        return brand

    @staticmethod
    async def update_brand(
        db: Session,
        brand_id: int,
        data
    ):
        brand = BrandRepository.get_by_id(
            db,
            brand_id
        )

        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found"
            )

        return BrandRepository.update(
            db,
            brand,
            data.name
        )

    @staticmethod
    async def delete_brand(
        db: Session,
        brand_id: int
    ):
        brand = BrandRepository.get_by_id(
            db,
            brand_id
        )

        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found"
            )

        BrandRepository.delete(
            db,
            brand
        )

        return {
            "message": "Brand deleted successfully"
        }