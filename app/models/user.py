from enum import Enum
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime # <--- Added DateTime, ForeignKey
from sqlalchemy.sql import func  # <--- Added func
from app.core.database import Base
from sqlalchemy.orm import relationship
from app.models.request import ManagerRequest  # To avoid circular imports

class UserRole(str, Enum):
    ADMIN = "admin"
    EVENT_MANAGER = "event_manager"
    USER = "user"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="user") 
    is_active = Column(Boolean, default=True)
    # 1. Timestamps: Automatically set the time when created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 2. Auditing: Who created this user? (Links to the 'id' of another user)
    # It must be nullable=True because the first Admin has no creator.
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    # ... inside class User ...
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # --- ADD THIS LINE ---
    events = relationship("Event", back_populates="organizer")
    # -------------------
    # Inside User class
    manager_request = relationship("ManagerRequest", back_populates="user", uselist=False)
