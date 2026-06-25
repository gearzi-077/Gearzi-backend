# backend/app/core/security.py
from passlib.context import CryptContext
import re

# 🔐 Password hashing context (Argon2 - modern, secure, no 72-byte limit)
pwd_context = CryptContext(
    schemes=["argon2"],  # ✅ Changed from ["bcrypt"] to ["argon2"]
    deprecated="auto",
    # Optional: tune Argon2 params for your hardware
    # argon2__rounds=30,
    # argon2__salt_size=16,
)

def hash_password(password: str) -> str:
    """
    Hash a plaintext password using Argon2.
    Returns: The hashed password string (includes salt + params).
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against an Argon2-hashed password.
    Returns: True if match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Enforce password requirements.
    Returns: (is_valid: bool, message: str)
    """
    # Argon2 has no practical length limit, but enforce reasonable max
    if len(password) > 128:
        return False, "Password cannot exceed 128 characters"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number"
    return True, "Password meets requirements"