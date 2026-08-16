"""
SQLAlchemy engine + session management.

Works with PostgreSQL out of the box (see docker-compose.yml). Swapping to
MySQL only requires changing DATABASE_URL, e.g.:
  mysql+pymysql://user:password@localhost:3306/pharma_complaints
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings

settings = get_settings()

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create tables if they don't exist yet. Simple approach suitable for
    this assessment; a production system would use Alembic migrations."""
    from app import models  # noqa: F401 (ensures models are registered)

    Base.metadata.create_all(bind=engine)
