# backend/app/routes/auth_routes.py
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth_dependencies import get_current_user
from app.dependencies.admin_dependencies import require_admin_role
from app.schemas.auth_schema import SignupRequest, LoginRequest, Token, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

# ✅ ✅ ✅ CRITICAL FIX: Explicit OPTIONS handlers MUST come BEFORE POST handlers ✅ ✅ ✅
@router.options("/login")
async def login_options(request: Request):
    """Handle CORS preflight for /auth/login"""
    origin = request.headers.get("origin", "*")
    return JSONResponse(
        content="",
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "86400",
        }
    )

@router.options("/signup")
async def signup_options(request: Request):
    """Handle CORS preflight for /auth/signup"""
    origin = request.headers.get("origin", "*")
    return JSONResponse(
        content="",
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "86400",
        }
    )

@router.options("/me")
async def me_options(request: Request):
    """Handle CORS preflight for /auth/me"""
    origin = request.headers.get("origin", "*")
    return JSONResponse(
        content="",
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "86400",
        }
    )

# ✅ Test endpoint
@router.get("/test")
async def auth_test():
    return {"message": "Auth router is active ✅"}

# ✅ Signup endpoint (defined AFTER OPTIONS handler)
@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: SignupRequest, db: Session = Depends(get_db)):
    user = await AuthService.signup(
        db=db,
        email=user_data.email,
        phone=user_data.phone,
        name=user_data.name,
        password=user_data.password
    )
    return user

# ✅ Login endpoint (defined AFTER OPTIONS handler)
@router.post("/login", response_model=Token)
async def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    return await AuthService.login(
        db=db,
        email=credentials.email,
        phone=credentials.phone,
        password=credentials.password
    )

# ✅ Get current user endpoint
@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# ✅ Admin-only endpoint
@router.get("/admin-only", dependencies=[Depends(require_admin_role)])
async def admin_test(current_user: dict = Depends(get_current_user)):
    return {
        "message": "✅ Admin access granted",
        "user": current_user,
        "secret_data": "This is only visible to admins"
    }