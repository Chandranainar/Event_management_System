from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth
from app.models import event # <--- Add this so Alembic detects it
app = FastAPI(title="Event Management Platform")
from app.api.v1 import auth, events # <--- Import events
# --- NEW: Enable CORS ---
# ... inside app/main.py ...
from pydantic import BaseModel, EmailStr
from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.api.v1.dependencies import get_current_admin_user

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",    # Add this
    "http://127.0.0.1:5173",    # Add this
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (POST, GET, PUT, DELETE)
    allow_headers=["*"],  # Allow all headers (Authorization, etc.)
)
# ------------------------

app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(events.router, prefix="/events", tags=["Events"])
@app.get("/")
async def root():
    return {"message": "Backend is running. Connect via React!"}
# schema.py
class AdminUserEdit(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None

# main.py
@app.put("/admin/users/{user_id}")
def update_user_details(
    user_id: int, 
    user_data: AdminUserEdit, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update only the fields provided
    if user_data.full_name:
        user.full_name = user_data.full_name
    if user_data.email:
        user.email = user_data.email
    if user_data.is_active is not None:
        user.is_active = user_data.is_active

    db.commit()
    return {"message": "User details updated successfully"}