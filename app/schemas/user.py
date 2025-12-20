from pydantic import BaseModel, EmailStr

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
    name: str
    email: EmailStr
    role: str
    is_active: bool

    class Config:
        from_attributes = True