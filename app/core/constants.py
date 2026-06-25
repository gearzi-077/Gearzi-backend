# backend/app/core/constants.py
from enum import Enum

# 🔐 User Roles
class UserRole(str, Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"

# ⏱️ JWT Token Settings
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
ALGORITHM = "HS256"

# ❌ Error Messages (Centralized for consistency)
ERROR_EMAIL_EXISTS = "Email already registered"
ERROR_INVALID_CREDENTIALS = "Invalid email or password"
ERROR_UNVERIFIED_EMAIL = "Please verify your email first"
ERROR_ACCOUNT_DEACTIVATED = "Account has been deactivated"
ERROR_TOKEN_INVALID = "Invalid or expired token"
ERROR_TOKEN_MISSING = "Not authenticated: Missing Bearer token"
ERROR_ADMIN_REQUIRED = "Admin access required"

# 🔐 Password Policy
PASSWORD_MIN_LENGTH = 8
PASSWORD_REQUIRE_UPPERCASE = True
PASSWORD_REQUIRE_LOWERCASE = True
PASSWORD_REQUIRE_DIGIT = True
PASSWORD_REQUIRE_SPECIAL = False  # Set to True if you want special chars required

# 🌐 API Settings
API_V1_PREFIX = "/api/v1"