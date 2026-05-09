from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class AdminBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    organization: Optional[str] = None
    role: str = "admin"

class AdminCreate(AdminBase):
    password: str
    admin_code: str  # Special code required for admin registration

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminOut(BaseModel):
    id: str  # MongoDB ObjectId as string
    email: EmailStr
    username: str
    full_name: str
    organization: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    profile_picture: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True
        populate_by_name = True

class AdminToken(BaseModel):
    access_token: str
    token_type: str
    admin_id: str  # MongoDB ObjectId as string
    username: str
    email: str
    role: str

class AdminUpdate(BaseModel):
    full_name: Optional[str] = None
    organization: Optional[str] = None
    profile_picture: Optional[str] = None

class AdminPasswordChange(BaseModel):
    current_password: str
    new_password: str
