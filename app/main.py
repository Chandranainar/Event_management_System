from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from starlette.requests import Request
# Database & Config
from app.core.database import engine, Base
from app.core.config import settings
from app.models import user as user_model
from app.models import request as request_model
from app.models import event as event_model
from app.models import registration as registration_model
from fastapi.staticfiles import StaticFiles
# Import Schemas with a specific name
from app.schemas import user as user_schema
from app.schemas import request as request_schema
from app.schemas import event as event_schema
from app.schemas import registration as registration_schema  # Ensure schemas are imported
# Import Routers
from app.api.v1 import auth, organizer, events, admin  # We will create admin.py next

# --- LIFESPAN: Database Creation on Startup ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Startup: Checking Database Tables...")
    async with engine.begin() as conn:
        # We import models inside here so SQLAlchemy 'knows' about them before creating
        from app.models import user, request, event ,registration
        await conn.run_sync(Base.metadata.create_all)
    print("Startup: Database Tables Ready.")
    yield
    print("Shutdown: Cleaning up...")

# --- APP INSTANCE ---
app = FastAPI(
    title="Event Management Platform",
    version="1.0",
    lifespan=lifespan
)

# --- CORS (Configured Once) ---
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- REGISTER ROUTERS ---
# We use a clean /api/v1 prefix for everything
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(events.router, prefix="/api/v1/events", tags=["Events"])
app.include_router(organizer.router, prefix="/api/v1/organizer", tags=["Organizer Requests"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/")
async def root():
    return {"message": "Backend is running. Connect via React!"}
