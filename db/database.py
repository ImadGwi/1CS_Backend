from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy.orm import DeclarativeBase

from core.config import settings


# -----------------------------
# Engine
# -----------------------------
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,           # Disable SQL logs
    pool_pre_ping=True,   # Prevent stale connections
)


# -----------------------------
# Session
# -----------------------------
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# -----------------------------
# Base Model
# -----------------------------
class Base(DeclarativeBase):
    pass


# -----------------------------
# Dependency
# -----------------------------
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# -----------------------------
# Create Tables (Dev Only)
# -----------------------------
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
