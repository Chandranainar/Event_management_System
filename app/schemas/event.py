from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID

# --- Session Schemas ---
class EventSessionBase(BaseModel):
    start_time: datetime
    end_time: datetime
    join_link: Optional[str] = None
    location: Optional[str] = None

class EventSessionCreate(EventSessionBase):
    pass

class EventSessionResponse(EventSessionBase):
    id: UUID
    event_id: UUID

    class Config:
        from_attributes = True

# --- Event Schemas ---
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    event_type: str = Field(..., pattern="^(ONLINE|OFFLINE)$")
    capacity: int = Field(..., gt=0)

class EventCreate(EventBase):
    sessions: List[EventSessionCreate] # Create sessions WITH event

class EventResponse(EventBase):
    id: UUID
    status: str
    organizer_id: UUID
    created_at: datetime
    sessions: List[EventSessionResponse] = []

    class Config:
        from_attributes = True