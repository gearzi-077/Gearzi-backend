# backend/app/services/auth_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.security import hash_password, verify_password, validate_password_strength
from app.repositories.user_repository import UserRepository
from app.utils.jwt_handler import create_access_token, create_refresh_token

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
        
        # 2. Check if identifier already exists
        identifier = email or phone
        if identifier and UserRepository.get_by_identifier(db, identifier):
            raise HTTPException(status_code=400, detail=f"{identifier} is already registered")
        
        # 3. Hash password & create user
        hashed_pw = hash_password(password)
        return UserRepository.create(
            db=db,
            email=email,
            phone=phone,
            name=name,
            hashed_password=hashed_pw,
            role="customer"
        )
    
    @staticmethod
    async def login(
        db: Session, 
        email: str | None, 
        phone: str | None, 
        password: str
    ):
        # 1. Find user by email OR phone
        identifier = email or phone
        user = UserRepository.get_by_identifier(db, identifier)
        
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # 2. Generate REAL JWT tokens
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role}
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user.id)}
        )
        
        # 3. Return tokens + user data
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