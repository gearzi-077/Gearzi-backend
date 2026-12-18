# backend/app/routes/auth_routes.py
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.rate_limit import login_limiter
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.auth_schema import SignupRequest, LoginRequest, Token, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

# CORS preflight is handled by CORSMiddleware (app/main.py) using ALLOWED_ORIGINS.


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: SignupRequest, request: Request, db: Session = Depends(get_db)):
    login_limiter.check(f"signup:{_client_ip(request)}")
    return await AuthService.signup(
        db=db,
        email=user_data.email,
        phone=user_data.phone,
        name=user_data.name,
        password=user_data.password
    )


@router.post("/login", response_model=Token)
async def login(credentials: LoginRequest, request: Request, db: Session = Depends(get_db)):
    identifier = (credentials.email or credentials.phone or "").lower()
    # Throttle per IP and per account to slow down password guessing
    login_limiter.check(f"ip:{_client_ip(request)}")
    login_limiter.check(f"id:{identifier}")
    return await AuthService.login(
        db=db,
        email=credentials.email,
        phone=credentials.phone,
        password=credentials.password
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
