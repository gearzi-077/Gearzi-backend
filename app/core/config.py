from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    PROJECT_NAME: str = "Gearzi API"
    VERSION: str = "0.1.0"

    SECRET_KEY: str = "dev-secret-key-change-in-prod"
    ALGORITHM: str = "HS256"
    # The frontend has no refresh flow, so this is how long a login lasts
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    DATABASE_URL: str = "sqlite:///./dev.db"

    ALLOWED_ORIGINS: str = (
        "http://localhost:3000,"
        "http://127.0.0.1:3000"
    )

    ENVIRONMENT: str = "development"

    # =========================
    # Cloudinary
    # =========================
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    # =========================
    # Twilio WhatsApp
    # =========================
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_WHATSAPP_NUMBER: str = ""
    
    # Owner's WhatsApp number that receives new booking requests, e.g. +919876543210
    GEARZI_ADMIN_WHATSAPP: str = ""

    # Public website URL, used for the admin-dashboard link in owner notifications
    FRONTEND_URL: str = ""

    @field_validator("DATABASE_URL")
    @classmethod
    def normalize_database_url(cls, v: str) -> str:
        # Hosts like Supabase/Render hand out "postgres://", which SQLAlchemy 2.x rejects
        if v.startswith("postgres://"):
            v = v.replace("postgres://", "postgresql://", 1)
        # Supabase only accepts SSL connections
        if "supabase.co" in v or "supabase.com" in v:
            if "sslmode=" not in v:
                v += ("&" if "?" in v else "?") + "sslmode=require"
        return v

    @model_validator(mode="after")
    def check_production_settings(self):
        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == "dev-secret-key-change-in-prod":
                raise ValueError("SECRET_KEY must be set in production")
            if len(self.SECRET_KEY) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters in production")
            if self.DATABASE_URL.startswith("sqlite"):
                raise ValueError("DATABASE_URL must point to Postgres in production")
        return self

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()