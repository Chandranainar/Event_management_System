from pydantic import BaseModel
from datetime import datetime

class RegistrationResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    status: str # Added this so the frontend can show the status
    registered_at: datetime

    class Config:
        from_attributes = True  # Removed the comma here
class EventSummary(BaseModel):
    title: str
    date: datetime
    location: str

    class Config:
        from_attributes = True

class RegistrationRead(BaseModel):
    id: int
    status: str
    event_id: int
    event: EventSummary  # This is the magic part

    class Config:
        from_attributes = True