from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:

    @staticmethod
    def create(db: Session, data):

        product = Product(
            shop_id=data.shop_id,
            category_id=data.category_id,
            brand_id=data.brand_id,
            name=data.name,
            description=data.description,
            specifications=data.specifications,
            daily_rate=data.daily_rate,
            deposit_amount=data.deposit_amount,
            quantity=data.quantity
        )

        db.add(product)
        db.commit()
        db.refresh(product)

        return product

    @staticmethod
    def get_all(db: Session):
        return db.query(Product).all()

    @staticmethod
    def get_by_id(db: Session, product_id: int):
        return (
            db.query(Product)
            .filter(Product.id == product_id)
            .first()
        )

    @staticmethod
    def update(
        db: Session,
        product: Product,
        data
    ):
        product.shop_id = data.shop_id
        product.category_id = data.category_id
        product.brand_id = data.brand_id

        product.name = data.name

        product.description = data.description

        product.specifications = data.specifications

        product.daily_rate = data.daily_rate

        product.deposit_amount = data.deposit_amount

        product.quantity = data.quantity

        product.is_available = data.is_available

        product.is_active = data.is_active

        db.commit()
        db.refresh(product)

        return product

    @staticmethod
    def delete(
        db: Session,
        product: Product
    ):
        db.delete(product)
        db.commit()