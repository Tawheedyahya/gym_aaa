from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config.config import global_settings

DATABASE_URL = global_settings.DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    pool_size=5,         
    max_overflow=10,     
    pool_timeout=30,     
    pool_recycle=1800,   
    pool_pre_ping=True,  
    connect_args={"options": "-c timezone=utc"},
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
