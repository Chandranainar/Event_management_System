from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth

app = FastAPI(title="Event Management Platform")

# --- NEW: Enable CORS ---
origins = [
    "http://localhost:3000",  # React (Standard)
    "http://localhost:5173",  # React (Vite - Faster/Modern)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (POST, GET, PUT, DELETE)
    allow_headers=["*"],  # Allow all headers (Authorization, etc.)
)
# ------------------------

app.include_router(auth.router, prefix="/auth", tags=["Auth"])

@app.get("/")
async def root():
    return {"message": "Backend is running. Connect via React!"}