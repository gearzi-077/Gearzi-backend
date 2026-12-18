# backend/app/dependencies/auth_dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt import InvalidTokenError as JWTError
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.utils.jwt_handler import decode_token
from app.repositories.user_repository import UserRepository

security = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db)
) -> dict:
    """Decode the JWT and load the user. Role always comes from the DB, never the token."""
    if not credentials:
        raise _unauthorized("Not authenticated: Missing Bearer token")

    try:
        payload = decode_token(credentials.credentials)
    except JWTError:
        raise _unauthorized("Token expired or invalid")

    user_id = payload.get("sub")
    if user_id is None or payload.get("type") != "access":
        raise _unauthorized("Invalid token")

    try:
        user = UserRepository.get_by_id(db, int(user_id))
    except ValueError:
        raise _unauthorized("Invalid token")

    if user is None:
        raise _unauthorized("User not found")

    # Deactivated accounts lose access immediately, even with an unexpired token
    if user.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been deactivated",
        )

    return {
        "id": user.id,
        "email": user.email,
        "phone": user.phone,
        "name": user.name,
        "role": user.role,
    }
