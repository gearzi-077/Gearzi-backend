# backend/app/repositories/user_repository.py
from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:
    @staticmethod
    def create(
        db: Session, 
        email: str | None, 
        phone: str | None, 
        name: str, 
        hashed_password: str, 
        role: str = "customer"
    ) -> User:
        """Create a new user with email OR phone (or both)"""
        db_user = User(
            email=email,
            phone=phone,
            name=name,
            hashed_password=hashed_password,
            role=role
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_by_phone(db: Session, phone: str) -> User | None:
        return db.query(User).filter(User.phone == phone).first()
    
    @staticmethod
    def get_by_identifier(db: Session, identifier: str) -> User | None:
        """Find user by email OR phone"""
        if "@" in identifier:
            user = UserRepository.get_by_email(db, identifier)
            if user:
                return user
        return UserRepository.get_by_phone(db, identifier)
    
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()