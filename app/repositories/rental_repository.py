from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Optional

from app.models.rental_request import RentalRequest
from app.models.rental_status import RentalStatus
from app.schemas.rental_schema import RentalRequestUpdateStatus


class RentalRepository:

    @staticmethod
    def create(
        db: Session,
        rental: RentalRequest
    ) -> RentalRequest:
        db.add(rental)
        db.commit()
        db.refresh(rental)

        return rental

    @staticmethod
    def get_all(
        db: Session
    ) -> List[RentalRequest]:
        return db.query(
            RentalRequest
        ).all()

    @staticmethod
    def get_by_id(
        db: Session,
        rental_id: int
    ) -> Optional[RentalRequest]:
        return (
            db.query(RentalRequest)
            .filter(
                RentalRequest.id == rental_id
            )
            .first()
        )

    @staticmethod
    def get_by_user(
        db: Session,
        user_id: int
    ) -> List[RentalRequest]:
        return (
            db.query(RentalRequest)
            .filter(
                RentalRequest.user_id == user_id
            )
            .all()
        )

    # ✅ Added: Get specific rental belonging to a specific user
    @staticmethod
    def get_user_rental(
        db: Session,
        user_id: int,
        rental_id: int
    ) -> Optional[RentalRequest]:
        return (
            db.query(RentalRequest)
            .filter(
                RentalRequest.user_id == user_id,
                RentalRequest.id == rental_id
            )
            .first()
        )

    # ✅ Added: Get all rentals belonging to a user, sorted newest first
    @staticmethod
    def get_user_rentals(
        db: Session,
        user_id: int
    ) -> List[RentalRequest]:
        return (
            db.query(RentalRequest)
            .filter(
                RentalRequest.user_id == user_id
            )
            .order_by(
                RentalRequest.created_at.desc()
            )
            .all()
        )

    @staticmethod
    def get_by_status(
        db: Session,
        status_value: str
    ) -> List[RentalRequest]:
        return (
            db.query(RentalRequest)
            .filter(
                RentalRequest.status == status_value
            )
            .order_by(
                RentalRequest.created_at.desc()
            )
            .all()
        )

    @staticmethod
    def update_status(
        db: Session,
        rental: RentalRequest,
        data: RentalRequestUpdateStatus
    ) -> RentalRequest:
        rental.status = data.status.value if hasattr(data.status, 'value') else data.status
        rental.admin_notes = data.admin_notes
        rental.quoted_amount = data.quoted_amount
        rental.advance_amount = data.advance_amount

        if data.status == RentalStatus.APPROVED:
            rental.approved_at = func.now()

        db.commit()
        db.refresh(rental)

        return rental

    @staticmethod
    def delete(
        db: Session,
        rental: RentalRequest
    ) -> None:
        db.delete(rental)
        db.commit()