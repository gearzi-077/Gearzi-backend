from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.product_image_repository import (
    ProductImageRepository
)

from app.repositories.product_repository import (
    ProductRepository
)

from app.services.cloudinary_service import (
    CloudinaryService
)


class ProductImageService:

    @staticmethod
    async def create_image(
        db: Session,
        data
    ):
        product = ProductRepository.get_by_id(
            db,
            data.product_id
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        if data.is_primary:
            ProductImageRepository.clear_primary_images(
                db,
                data.product_id
            )

        return ProductImageRepository.create(
            db,
            data
        )

    @staticmethod
    async def get_product_images(
        db: Session,
        product_id: int
    ):
        return ProductImageRepository.get_all_by_product(
            db,
            product_id
        )

    @staticmethod
    async def delete_image(
        db: Session,
        image_id: int
    ):
        image = ProductImageRepository.get_by_id(
            db,
            image_id
        )

        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )

        # Delete from Cloudinary first
        if image.public_id:
            await CloudinaryService.delete_image(
                image.public_id
            )

        # Delete DB record
        ProductImageRepository.delete(
            db,
            image
        )

        return {
            "message": "Image deleted successfully"
        }