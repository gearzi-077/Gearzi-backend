from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.product_repository import ProductRepository

from app.repositories.shop_repository import ShopRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.brand_repository import BrandRepository
from app.services.cloudinary_service import CloudinaryService


class ProductService:

    @staticmethod
    def _check_references(db: Session, data):
        if not ShopRepository.get_by_id(db, data.shop_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shop not found")
        if not CategoryRepository.get_by_id(db, data.category_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if not BrandRepository.get_by_id(db, data.brand_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")

    @staticmethod
    async def create_product(
        db: Session,
        data
    ):

        shop = ShopRepository.get_by_id(
            db,
            data.shop_id
        )

        if not shop:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Shop not found"
            )

        category = CategoryRepository.get_by_id(
            db,
            data.category_id
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

        brand = BrandRepository.get_by_id(
            db,
            data.brand_id
        )

        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found"
            )

        return ProductRepository.create(
            db,
            data
        )

    @staticmethod
    async def get_all_products(
        db: Session
    ):
        return ProductRepository.get_all(db)

    @staticmethod
    async def get_product_by_id(
        db: Session,
        product_id: int
    ):

        product = ProductRepository.get_by_id(
            db,
            product_id
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        return product

    @staticmethod
    async def update_product(
        db: Session,
        product_id: int,
        data
    ):

        product = ProductRepository.get_by_id(
            db,
            product_id
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        ProductService._check_references(db, data)

        return ProductRepository.update(
            db,
            product,
            data
        )

    @staticmethod
    async def delete_product(
        db: Session,
        product_id: int
    ):

        product = ProductRepository.get_by_id(
            db,
            product_id
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        # Products with rental history are archived, not deleted, so past
        # orders keep pointing at a real product.
        if product.rentals:
            product.is_active = False
            product.is_available = False
            db.commit()
            return {
                "message": "Product has rental history, so it was archived and hidden from customers"
            }

        public_ids = [img.public_id for img in product.images if img.public_id]
        ProductRepository.delete(
            db,
            product
        )

        # Clean up the photos in Cloudinary; a failure here shouldn't fail the delete
        for public_id in public_ids:
            try:
                await CloudinaryService.delete_image(public_id)
            except Exception as e:
                print(f"Cloudinary cleanup failed for {public_id}: {e}")

        return {
            "message": "Product deleted successfully"
        }