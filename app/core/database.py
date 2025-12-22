from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# SQLite Async URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./event_db.db"
)

# Async Engine
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Set False in production
    future=True
)

# Async Session
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base Class for Models
Base = declarative_base()

# Dependency for FastAPI
async def get_async_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
