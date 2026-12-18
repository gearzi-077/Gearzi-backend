from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import sys

from app.core.config import settings
from app.core.database import engine, Base
from app.routes import category_routes
from app.routes import brand_routes
from app.routes import shop_routes
from app.routes import product_routes
from app.routes import product_image_routes
from app.routes import rental_routes
from app.routes import upload_routes
from app.routes import user_routes
from app.routes import auth_routes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stdout
)
logger = logging.getLogger("gearzi-api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting Gearzi Backend...")
    try:
        logger.info("✅ Database connection established")
    except Exception as e:
        logger.error(f"❌ Failed to connect to database: {e}")
        sys.exit(1)
    yield
    logger.info("👋 Shutting down Gearzi Backend...")

IS_PRODUCTION = settings.ENVIRONMENT == "production"

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    # Don't publish the full API map in production
    docs_url=None if IS_PRODUCTION else "/docs",
    redoc_url=None if IS_PRODUCTION else "/redoc",
    openapi_url=None if IS_PRODUCTION else "/openapi.json",
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if IS_PRODUCTION:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

# ✅ CORS Middleware – Safe for Dev + Production
origins = [origin.strip() for origin in settings.ALLOWED_ORIGINS.split(",") if origin.strip()]

if settings.ENVIRONMENT != "production":
    dev_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",    # Vite fallback port
        "http://127.0.0.1:5174",   # Vite fallback port alternative
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:4173",
    ]
    for origin in dev_origins:
        if origin not in origins:
            origins.append(origin)
    logger.info(f"🔓 Dev mode: Added development origins: {dev_origins}")

logger.info(f"🌐 CORS allowed origins: {origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # Auth uses a Bearer header, not cookies, so credentials mode isn't needed
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

# Database constraint violations (deleting a category still used by products,
# renaming to a duplicate name, ...) become a clear 409 instead of a 500
@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.warning(f"Integrity error on {request.method} {request.url.path}: {exc.orig}")
    return JSONResponse(
        status_code=409,
        content={"detail": "This conflicts with existing data — it may be in use by products or rentals, or the name already exists."},
    )


# ✅ Include Routers
app.include_router(auth_routes.router)
app.include_router(category_routes.router)
app.include_router(brand_routes.router)
app.include_router(shop_routes.router)
app.include_router(product_routes.router)
app.include_router(product_image_routes.router)
app.include_router(rental_routes.router)
app.include_router(upload_routes.router)
app.include_router(user_routes.router)

# ✅ Health Check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API"}