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
            customer_location=data.customer_location,
            customer_latitude=data.customer_latitude,
            customer_longitude=data.customer_longitude,
            notes=data.notes,
            status=RentalStatus.PENDING.value
        )

        saved_rental = RentalRepository.create(
            db,
            rental
        )

        # Owner gets a WhatsApp with the booking so they can check with the shop
        await WhatsAppService.notify_owner_new_request(saved_rental)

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

            "customer_location": rental.customer_location,
            "customer_latitude": rental.customer_latitude,
            "customer_longitude": rental.customer_longitude,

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

            await WhatsAppService.notify_customer_approved(updated_rental)

        elif data.status == RentalStatus.REJECTED:

            await WhatsAppService.notify_customer_rejected(updated_rental)

        return updated_rental