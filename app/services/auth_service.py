# backend/app/services/auth_service.py
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.security import hash_password, verify_password, validate_password_strength
from app.repositories.user_repository import UserRepository
from app.utils.jwt_handler import create_access_token, create_refresh_token

# Verified against when the account doesn't exist, so a login for an unknown
# email takes as long as one with a wrong password (no account enumeration by timing).
_DUMMY_HASH = hash_password("timing-equaliser-not-a-real-password")


class AuthService:
    @staticmethod
    async def signup(
        db: Session,
        email: str | None,
        phone: str | None,
        name: str,
        password: str
    ):
        # 1. Validate password strength
        is_valid, message = validate_password_strength(password)
        if not is_valid:
            raise HTTPException(status_code=400, detail=message)

        email = email.lower() if email else None

        # 2. Both identifiers must be unused
        if email and UserRepository.get_by_email(db, email):
            raise HTTPException(status_code=400, detail="This email is already registered")
        if phone and UserRepository.get_by_phone(db, phone):
            raise HTTPException(status_code=400, detail="This phone number is already registered")

        # 3. Hash password & create user (role is always customer — admins are created via create_admin.py)
        try:
            return UserRepository.create(
                db=db,
                email=email,
                phone=phone,
                name=name.strip(),
                hashed_password=hash_password(password),
                role="customer"
            )
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="An account with these details already exists")

    @staticmethod
    async def login(
        db: Session,
        email: str | None,
        phone: str | None,
        password: str
    ):
        identifier = email.lower() if email else phone
        user = UserRepository.get_by_identifier(db, identifier)

        password_ok = verify_password(password, user.hashed_password if user else _DUMMY_HASH)
        if not user or not password_ok:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if user.is_active is False:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account has been deactivated. Please contact Gearzi.",
            )

        access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "role": user.role
            }
        }
