from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.database import engine, Base

# ✅ IMPORTANT: Import all models so SQLAlchemy can create tables
from app.models import user, event, registration, event_session

from app.routers import event_manager


# ---------------------------
# Database lifecycle
# ---------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # (optional) cleanup on shutdown


# ---------------------------
# FastAPI App
# ---------------------------
app = FastAPI(
    title="Event Management System",
    description="Async Event Management API using FastAPI & SQLAlchemy",
    version="1.0.0",
    lifespan=lifespan
)

# ---------------------------
# Routers
# ---------------------------
app.include_router(event_manager.router)

# ---------------------------
# Health Check
# ---------------------------
@app.get("/")
async def root():
    return {
        "message": "Event Management System API is running 🚀"
    }
