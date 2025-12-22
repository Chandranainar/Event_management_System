from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

# -----------------------
# Request schema when a user registers for an event
# -----------------------
class RegistrationCreate(BaseModel):
    event_id: UUID

# -----------------------
# Response schema for returning registration info
# -----------------------
class RegistrationResponse(BaseModel):
    id: UUID
    user_id: UUID
    event_id: UUID
    status: str
    registered_at: datetime

    class Config:
        from_attributes = True
