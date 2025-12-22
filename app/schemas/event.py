from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class EventCreate(BaseModel):
    title: str
    description: str | None = None
    event_type: str
    capacity: int


class EventResponse(EventCreate):
    id: UUID
    status: str
    organizer_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
