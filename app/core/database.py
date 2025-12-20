from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# 1. Create the Async Engine (Updated for SQLite)
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    # This line is REQUIRED for SQLite
    connect_args={"check_same_thread": False}
)

# 2. Create the Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# 3. Base Class for Models
class Base(DeclarativeBase):
    pass

# 4. Dependency for API Routes
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session