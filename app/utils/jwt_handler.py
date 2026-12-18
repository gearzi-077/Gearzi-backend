# backend/app/utils/jwt_handler.py
from datetime import datetime, timedelta, timezone
import jwt
from jwt import InvalidTokenError as JWTError
from app.core.config import settings
from app.core.constants import REFRESH_TOKEN_EXPIRE_DAYS, ALGORITHM

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT access token"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    """Create a signed JWT refresh token (longer expiry)"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    """Decode and verify a JWT token"""
    # algorithms is pinned, so a token can't pick its own (e.g. "none") algorithm
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])