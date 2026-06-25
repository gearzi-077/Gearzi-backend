from sqlalchemy.orm import Session

from app.models.shop import Shop


class ShopRepository:

    @staticmethod
    def create(db: Session, data):
        shop = Shop(
            name=data.name,
            owner_name=data.owner_name,
            phone=data.phone,
            email=data.email,
            location=data.location,
            notes=data.notes
        )

        db.add(shop)
        db.commit()
        db.refresh(shop)

        return shop

    @staticmethod
    def get_all(db: Session):
        return db.query(Shop).all()

    @staticmethod
    def get_by_id(db: Session, shop_id: int):
        return (
            db.query(Shop)
            .filter(Shop.id == shop_id)
            .first()
        )

    @staticmethod
    def update(db: Session, shop: Shop, data):
        shop.name = data.name
        shop.owner_name = data.owner_name
        shop.phone = data.phone
        shop.email = data.email
        shop.location = data.location
        shop.notes = data.notes
        shop.is_active = data.is_active

        db.commit()
        db.refresh(shop)

        return shop

    @staticmethod
    def delete(db: Session, shop: Shop):
        db.delete(shop)
        db.commit()