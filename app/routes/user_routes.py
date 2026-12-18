# backend/app/routes/user_routes.py
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.admin_dependencies import require_admin_role
from app.models.rental_request import RentalRequest
from app.models.user import User
from app.repositories.rental_repository import RentalRepository
from app.schemas.rental_schema import RentalRequestResponse

# Admin-only customer management. Customers and admins live in the same `users`
# table; access is separated by role, enforced here and in require_admin_role.
router = APIRouter(
    prefix="/users",
    tags=["Users (admin)"],
    dependencies=[Depends(require_admin_role)],
)


class AdminUserResponse(BaseModel):
    id: int
    name: str
    email: str | None = None
    phone: str | None = None
    role: str
    is_active: bool
    created_at: datetime | None = None
    rental_count: int = 0
    last_rental_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class UserStatusUpdate(BaseModel):
    is_active: bool


@router.get("/", response_model=list[AdminUserResponse])
def list_users(role: str | None = "customer", db: Session = Depends(get_db)):
    rental_stats = (
        db.query(
            RentalRequest.user_id,
            func.count(RentalRequest.id).label("rental_count"),
            func.max(RentalRequest.created_at).label("last_rental_at"),
        )
        .group_by(RentalRequest.user_id)
        .subquery()
    )
    query = (
        db.query(User, rental_stats.c.rental_count, rental_stats.c.last_rental_at)
        .outerjoin(rental_stats, rental_stats.c.user_id == User.id)
        .order_by(User.created_at.desc())
    )
    if role:
        query = query.filter(User.role == role)

    return [
        AdminUserResponse(
            id=user.id,
            name=user.name,
            email=user.email,
            phone=user.phone,
            role=user.role,
            is_active=user.is_active is not False,
            created_at=user.created_at,
            rental_count=count or 0,
            last_rental_at=last_at,
        )
        for user, count, last_at in query.all()
    ]


@router.get("/{user_id}/rentals", response_model=list[RentalRequestResponse])
def get_user_rentals(user_id: int, db: Session = Depends(get_db)):
    if not db.get(User, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return RentalRepository.get_user_rentals(db, user_id)


@router.patch("/{user_id}/status", response_model=AdminUserResponse)
def set_user_status(
    user_id: int,
    data: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(require_admin_role),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == current_admin["id"] or user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin accounts can't be deactivated from the dashboard",
        )

    user.is_active = data.is_active
    db.commit()
    db.refresh(user)

    count = db.query(func.count(RentalRequest.id)).filter(RentalRequest.user_id == user.id).scalar()
    return AdminUserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        phone=user.phone,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        rental_count=count or 0,
    )
