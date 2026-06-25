from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.shop_repository import ShopRepository


class ShopService:

    @staticmethod
    async def create_shop(db: Session, data):
        return ShopRepository.create(
            db,
            data
        )

    @staticmethod
    async def get_all_shops(db: Session):
        return ShopRepository.get_all(db)

    @staticmethod
    async def get_shop_by_id(
        db: Session,
        shop_id: int
    ):
        shop = ShopRepository.get_by_id(
            db,
            shop_id
        )

        if not shop:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Shop not found"
            )

        return shop

    @staticmethod
    async def update_shop(
        db: Session,
        shop_id: int,
        data
    ):
        shop = ShopRepository.get_by_id(
            db,
            shop_id
        )

        if not shop:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Shop not found"
            )

        return ShopRepository.update(
            db,
            shop,
            data
        )

    @staticmethod
    async def delete_shop(
        db: Session,
        shop_id: int
    ):
        shop = ShopRepository.get_by_id(
            db,
            shop_id
        )

        if not shop:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Shop not found"
            )

        ShopRepository.delete(
            db,
            shop
        )

        return {
            "message": "Shop deleted successfully"
        }