from sqlalchemy.orm import Session

from app.models.brand import Brand


class BrandRepository:

    @staticmethod
    def create(db: Session, name: str):
        brand = Brand(name=name)

        db.add(brand)
        db.commit()
        db.refresh(brand)

        return brand

    @staticmethod
    def get_all(db: Session):
        return db.query(Brand).all()

    @staticmethod
    def get_by_id(db: Session, brand_id: int):
        return (
            db.query(Brand)
            .filter(Brand.id == brand_id)
            .first()
        )

    @staticmethod
    def get_by_name(db: Session, name: str):
        return (
            db.query(Brand)
            .filter(Brand.name == name)
            .first()
        )

    @staticmethod
    def update(
        db: Session,
        brand: Brand,
        name: str
    ):
        brand.name = name

        db.commit()
        db.refresh(brand)

        return brand

    @staticmethod
    def delete(
        db: Session,
        brand: Brand
    ):
        db.delete(brand)
        db.commit()