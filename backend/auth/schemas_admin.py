# File: auth/schemas_admin.py
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime

class AdminSignup(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    admin_invite_code: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v
    
    @validator('admin_invite_code')
    def validate_admin_code(cls, v):
        from .config import settings
        if v != settings.ADMIN_INVITE_CODE:
            raise ValueError('Invalid admin invite code')
        return v

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminResponse(BaseModel):
    id: str  # MongoDB ObjectId as string
    email: str
    full_name: str
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        populate_by_name = True

class AdminTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    admin: AdminResponse

class AdminRefreshTokenRequest(BaseModel):
    refresh_token: str

class AdminMessageResponse(BaseModel):
    message: str
    status: str = "success"
