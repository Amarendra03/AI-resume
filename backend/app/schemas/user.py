from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    phone_number: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[float] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[float] = None
    skills: Optional[List[str]] = None
    education: Optional[List[Dict[str, Any]]] = None
    social_links: Optional[Dict[str, str]] = None

class UserOut(BaseModel):
    id: str  # MongoDB ObjectId as string
    email: EmailStr
    username: str
    full_name: str
    is_active: bool
    is_verified: bool
    is_admin: bool
    phone_number: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_level: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[float] = None
    education: Optional[List[Dict[str, Any]]] = None
    social_links: Optional[Dict[str, str]] = None
    profile_picture: Optional[str] = None
    total_points: int
    current_streak: int
    longest_streak: int
    level: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True
        populate_by_name = True

class UserDashboard(BaseModel):
    user: UserOut
    stats: Dict[str, Any]
    recent_activities: List[Dict[str, Any]]
    upcoming_interviews: List[Dict[str, Any]]
    resume_score: Optional[float] = None
    confidence_score: Optional[float] = None

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[float] = None
    skills: Optional[List[str]] = None
    education: Optional[List[Dict[str, Any]]] = None
    social_links: Optional[Dict[str, str]] = None

class PasswordChange(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str
