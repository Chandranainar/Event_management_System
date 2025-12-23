from pydantic import BaseModel, EmailStr
from typing import Optional, Union
from pydantic import field_validator
from pydantic import BaseModel
from datetime import datetime
# 1. INPUT: For Registration
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

# 2. INPUT: For Login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 3. OUTPUT: For Responses
class UserResponse(BaseModel):
    id: int
    name: Optional[str] = None
    email: EmailStr
    role: str
    # We allow this to be an Integer or the String "system"
    created_by: Optional[Union[int, str]] = None 

    @field_validator('created_by', mode='before')
    @classmethod
    def format_created_by(cls, value):
        # Logic: If the database value is None, it means the System created it.
        if value is None:
            return "system"
        return value

    class Config:
        from_attributes = True

class UserUpdateSchema(BaseModel):
    name: str | None = None
    role: str | None = None
    is_active: bool | None = None
class RequestCreate(BaseModel):
    reason: str

class RequestResponse(BaseModel):
    id: int
    user_id: int
    reason: str
    status: str
    created_at: datetime
    
    # We will need the user's name to show to the Admin
    user_name: str | None = None 
    user_email: str | None = None

    class Config:
        from_attributes = True