"""
MongoDB User model using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Document):
    """User model for MongoDB"""
    email: Indexed(EmailStr, unique=True)
    username: Indexed(str, unique=True)
    hashed_password: str
    full_name: str
    is_active: bool = True
    is_verified: bool = False
    is_admin: bool = False
    profile_picture: Optional[str] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_level: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[float] = None
    education: Optional[List[Dict[str, Any]]] = None
    social_links: Optional[Dict[str, str]] = None
    
    # Gamification
    total_points: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    level: str = "beginner"
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    class Settings:
        name = "users"
        indexes = ["email", "username"]
    
    def verify_password(self, plain_password: str) -> bool:
        from app.core.security import verify_password
        return verify_password(plain_password, self.hashed_password)

    def set_password(self, plain_password: str):
        from app.core.security import hash_password
        self.hashed_password = hash_password(plain_password)

