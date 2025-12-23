import asyncio
from sqlalchemy import select
from app.core.database import Base, engine, AsyncSessionLocal # <--- Changed here
from app.core.security import get_password_hash

# --- IMPORTS ---
from app.models.user import User, UserRole
from app.models.request import ManagerRequest 
from app.models.event import Event

async def create_tables():
    print("🏗️  Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created successfully.")

async def create_system_admin():
    # Use AsyncSessionLocal() directly to create the session
    async with AsyncSessionLocal() as db: 
        print("🔍 Checking for existing admin...")
        result = await db.execute(select(User).where(User.email == "admin@eventflow.com"))
        existing_admin = result.scalars().first()

        if existing_admin:
            print("⚠️  System Admin already exists.")
            return

        print("👤 Creating System Admin user...")
        admin = User(
            name="System Admin",
            email="admin@eventflow.com",
            password_hash=get_password_hash("admin123"),
            role=UserRole.ADMIN,
            is_active=True,
            created_by=None 
        )
        
        db.add(admin)
        await db.commit()
        print("✅ System Admin created successfully.")

async def main():
    await create_tables()
    await create_system_admin()

if __name__ == "__main__":
    asyncio.run(main())