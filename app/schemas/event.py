from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Base properties (shared)
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    location: str
    date_time: datetime

# INPUT: What users send to create an event
class EventCreate(EventBase):
    pass

# OUTPUT: What the API sends back to the Home Page
class EventResponse(EventBase):
    id: int
    organizer_id: int

    class Config:
        from_attributes = True