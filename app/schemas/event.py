from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# ---------------------------
# BASE SCHEMA
# ---------------------------
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    date: datetime
    location: str
    capacity: int
    event_type: str   # "online" | "offline"

# ---------------------------
# CREATE SCHEMA
# ---------------------------
class EventCreate(EventBase):
    status: Optional[str] = None  # Optional initial status (DRAFT/ACTIVE)

# ---------------------------
# UPDATE SCHEMA
# ---------------------------
class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    date: Optional[datetime] = None
    location: Optional[str] = None
    capacity: Optional[int] = None
    event_type: Optional[str] = None
    status: Optional[str] = None  # DRAFT | PUBLISHED | CLOSED

    class Config:
        from_attributes = True

# ---------------------------
# RESPONSE SCHEMA
# ---------------------------
class EventResponse(EventBase):
    id: int
    organizer_id: int
    created_at: datetime
    status: str

    class Config:
        from_attributes = True
