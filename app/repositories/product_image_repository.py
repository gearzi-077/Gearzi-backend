from sqlalchemy.orm import Session

from app.models.product_image import ProductImage


class ProductImageRepository:

    @staticmethod
    def create(
        db: Session,
        data
    ):
        image = ProductImage(
            product_id=data.product_id,
            image_url=data.image_url,
            public_id=data.public_id,
            is_primary=data.is_primary
        )

        db.add(image)
        db.commit()
        db.refresh(image)

        return image

    @staticmethod
    def get_all_by_product(
        db: Session,
        product_id: int
    ):
        return (
            db.query(ProductImage)
            .filter(
                ProductImage.product_id == product_id
            )
            .all()
        )

    @staticmethod
    def get_by_id(
        db: Session,
        image_id: int
    ):
        return (
            db.query(ProductImage)
            .filter(
                ProductImage.id == image_id
            )
            .first()
        )

    @staticmethod
    def clear_primary_images(
        db: Session,
        product_id: int
    ):
        images = (
            db.query(ProductImage)
            .filter(
                ProductImage.product_id == product_id
            )
            .all()
        )

        for image in images:
            image.is_primary = False

        db.commit()

    @staticmethod
    def delete(
        db: Session,
        image: ProductImage
    ):
        db.delete(image)
        db.commit()