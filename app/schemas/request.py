from pydantic import BaseModel
from datetime import datetime

class OrganizerRequestOut(BaseModel):
    id: int
    user_id: int
    organization_name: str
    organization_id: str
    id_proof_path: str
    status: str
    reason: str | None = None
    
    # Add this to the schema
    created_at: datetime

    class Config:
        from_attributes = True
    id: int
    user_id: int
    organization_name: str
    organization_id: str
    id_proof_path: str
    status: str
    reason: str | None = None
    created_at: datetime | None = None

    class Config:
        from_attributes = True

# Missing class that caused the ImportError
class ManagerRequestUpdate(BaseModel):
    status: str  # Frontend sends "approved" or "rejected"