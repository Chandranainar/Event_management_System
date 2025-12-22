from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field

# -----------------------
# Request schema for creating event sessions
# -----------------------
class EventSessionCreate(BaseModel):
    start_time: datetime
    end_time: datetime
    join_link: str | None = None
    location: str | None = None

# -----------------------
# Response schema for returning session info
# -----------------------
class EventSessionResponse(EventSessionCreate):
    id: UUID
    event_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
