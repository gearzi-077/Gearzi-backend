# backend/app/dependencies/admin_dependencies.py
from fastapi import Depends, HTTPException, status
from app.dependencies.auth_dependencies import get_current_user

def require_admin_role(current_user: dict = Depends(get_current_user)):
    """Restrict access to admin users only"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user