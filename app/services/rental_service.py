from datetime import date, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.rental_request import RentalRequest
from app.models.rental_status import RentalStatus

from app.repositories.product_repository import (
    ProductRepository
)

from app.repositories.rental_repository import (
    RentalRepository
)

from app.services.whatsapp_service import (
    WhatsAppService
)


class RentalService:

    @staticmethod
    async def create_request(
        db: Session,
        user_id: int,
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

        if not product.is_active or not product.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{product.name} is not available for rent right now"
            )

        # One day of slack covers timezone differences between client and server
        if data.start_date.date() < date.today() - timedelta(days=1):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Start date cannot be in the past"
            )

        rental = RentalRequest(
            user_id=user_id,
            product_id=data.product_id,
            customer_phone=data.customer_phone,
            start_date=data.start_date,
            end_date=data.end_date,
            notes=data.notes,
            status=RentalStatus.PENDING.value
        )

        saved_rental = RentalRepository.create(
            db,
            rental
        )

        await WhatsAppService.send_new_rental_request_to_admin(
            customer_phone=data.customer_phone,
            product_name=product.name,
            start_date=data.start_date,
            end_date=data.end_date,
            notes=data.notes
        )

        return saved_rental

    @staticmethod
    async def get_all_requests(
        db: Session
    ):
        return RentalRepository.get_all(
            db
        )

    @staticmethod
    async def get_requests_by_status(
        db: Session,
        status_value: str
    ):

        allowed_statuses = {
            RentalStatus.PENDING.value,
            RentalStatus.APPROVED.value,
            RentalStatus.REJECTED.value,
            RentalStatus.COMPLETED.value,
            RentalStatus.CANCELLED.value
        }

        if status_value not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Invalid rental status. "
                    "Allowed values: pending, approved, "
                    "rejected, completed, cancelled"
                )
            )

        return RentalRepository.get_by_status(
            db,
            status_value
        )

    # ✅ Added: Get all rentals for the specific user
    @staticmethod
    async def get_my_rentals(
        db: Session,
        user_id: int
    ):
        return RentalRepository.get_user_rentals(
            db,
            user_id
        )

    # ✅ Added: Get a specific rental belonging to a user
    @staticmethod
    async def get_my_rental(
        db: Session,
        user_id: int,
        rental_id: int
    ):
        rental = RentalRepository.get_user_rental(
            db,
            user_id,
            rental_id
        )

        if not rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )

        return rental

    @staticmethod
    async def get_request(
        db: Session,
        rental_id: int
    ):

        rental = RentalRepository.get_by_id(
            db,
            rental_id
        )

        if not rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental request not found"
            )

        return rental

    @staticmethod
    async def get_rental_details(
        db: Session,
        rental_id: int
    ):

        rental = RentalRepository.get_by_id(
            db,
            rental_id
        )

        if not rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental request not found"
            )

        return {
            "rental_id": rental.id,

            "customer_name": rental.user.name,
            "customer_email": rental.user.email,
            "customer_phone": rental.customer_phone,

            "product_name": rental.product.name,
            "daily_rate": rental.product.daily_rate,
            "deposit_amount": rental.product.deposit_amount,

            "shop_name": rental.product.shop.name,
            "shop_location": rental.product.shop.location,
            "shop_phone": rental.product.shop.phone,

            "status": rental.status,

            "start_date": rental.start_date,
            "end_date": rental.end_date,

            "notes": rental.notes,

            "quoted_amount": rental.quoted_amount,
            "advance_amount": rental.advance_amount
        }

    @staticmethod
    async def update_status(
        db: Session,
        rental_id: int,
        data
    ):

        rental = RentalRepository.get_by_id(
            db,
            rental_id
        )

        if not rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental request not found"
            )

        updated_rental = RentalRepository.update_status(
            db,
            rental,
            data
        )

        if data.status == RentalStatus.APPROVED:

            await WhatsAppService.send_rental_approved(
                phone=updated_rental.customer_phone,
                product_name=updated_rental.product.name,
                quoted_amount=updated_rental.quoted_amount,
                advance_amount=updated_rental.advance_amount
            )

        elif data.status == RentalStatus.REJECTED:

            await WhatsAppService.send_rental_rejected(
                phone=updated_rental.customer_phone,
                product_name=updated_rental.product.name,
                admin_notes=updated_rental.admin_notes
            )

        return updated_rental