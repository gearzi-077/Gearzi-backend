from fastapi import FastAPI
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

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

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
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Include Routers
from app.routes import auth_routes
app.include_router(auth_routes.router)
app.include_router(category_routes.router)
app.include_router(brand_routes.router)
app.include_router(shop_routes.router)
app.include_router(product_routes.router)
app.include_router(product_image_routes.router)
app.include_router(rental_routes.router)
app.include_router(upload_routes.router)

# ✅ Health Check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API"}