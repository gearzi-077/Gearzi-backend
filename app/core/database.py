from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Checks connection before use
    pool_size=5,  # Keep small: Supabase pooler caps connections per project
    max_overflow=5,
    pool_recycle=300,  # Drop idle connections before the pooler closes them
    echo=settings.ENVIRONMENT == "development"  # Logs SQL in dev
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()