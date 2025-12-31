from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings
import asyncio

# -------------------------------------------------
# 1. Create the Async Engine (SQLite)
# -------------------------------------------------
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    connect_args={"check_same_thread": False}  # Required for SQLite
)

# -------------------------------------------------
# 2. Create the Session Factory
# -------------------------------------------------
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# -------------------------------------------------
# 3. Base Class for Models
# -------------------------------------------------
class Base(DeclarativeBase):
    pass

# -------------------------------------------------
# 4. Dependency for API Routes
# -------------------------------------------------
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# -------------------------------------------------
# 5. Function to create tables (sync for SQLite)
# -------------------------------------------------
def init_db():
    from app.models.event import Event  # Import all your models here
    # You can import other models: User, Registration, etc.
    Base.metadata.create_all(bind=engine.sync_engine)  # Use sync_engine for table creation

# -------------------------------------------------
# 6. Run table creation when starting the app (optional)
# -------------------------------------------------
if __name__ == "__main__":
    init_db()
    print("Tables created successfully!")
