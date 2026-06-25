from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.product_repository import ProductRepository

from app.repositories.shop_repository import ShopRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.brand_repository import BrandRepository


class ProductService:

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

        ProductRepository.delete(
            db,
            product
        )

        return {
            "message": "Product deleted successfully"
        }