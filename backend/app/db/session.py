from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy Async Engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=(settings.ENVIRONMENT.lower() == "development"),
    future=True,
    pool_pre_ping=True,  # Automatically check database connection health
    pool_size=10,        # Max permanent connections in pool
    max_overflow=20,     # Temporary burst connection limit
)

# Create Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an async database session per request.
    Ensures session is closed cleanly after request completion.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as exc:
            await session.rollback()
            logger.error(f"Database session rolled back due to exception: {str(exc)}")
            raise
        finally:
            await session.close()
