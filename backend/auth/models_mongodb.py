# File: auth/models_mongodb.py
"""
MongoDB models using Beanie ODM for auth module
"""
from beanie import Document, Indexed
from pydantic import EmailStr, Field
from datetime import datetime
from typing import Optional
from passlib.context import CryptContext

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Admin(Document):
    """Admin model for MongoDB"""
    email: Indexed(EmailStr, unique=True)
    username: Optional[str] = None
    hashed_password: str = ""  # Default empty string to allow set_password() after init
    full_name: str
    is_active: bool = True
    is_verified: bool = False
    role: str = "admin"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    class Settings:
        name = "admins"
        indexes = ["email", "username"]
    
    def set_password(self, password: str):
        from .security import hash_password
        self.hashed_password = hash_password(password)
    
    def verify_password(self, password: str) -> bool:
        from .security import verify_password
        return verify_password(password, self.hashed_password)

class User(Document):
    """User model for MongoDB"""
    email: Indexed(EmailStr, unique=True)
    username: str
    hashed_password: str = ""  # Default empty string to allow set_password() after init
    full_name: str
    is_active: bool = True
    is_verified: bool = False
    role: str = "user"
    phone_number: Optional[str] = None
    location: Optional[str] = None
    current_role: Optional[str] = None
    company: Optional[str] = None
    years_of_experience: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    class Settings:
        name = "users"
        indexes = ["email", "username"]
    
    def set_password(self, password: str):
        from .security import hash_password
        self.hashed_password = hash_password(password)
    
    def verify_password(self, password: str) -> bool:
        from .security import verify_password
        return verify_password(password, self.hashed_password)

class RefreshToken(Document):
    """Refresh token model for MongoDB"""
    token: Indexed(str, unique=True)
    user_id: str  # MongoDB ObjectId as string
    user_type: str  # "user" or "admin"
    is_revoked: bool = False
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "refresh_tokens"
        indexes = ["token", "user_id"]

class EmailSettings(Document):
    """Email settings model for MongoDB"""
    setting_name: Indexed(str, unique=True)
    setting_value: str
    description: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    updated_by: Optional[str] = None  # Admin ID as string
    
    class Settings:
        name = "email_settings"
        indexes = ["setting_name"]

class EmailVerificationToken(Document):
    """Email verification token model for MongoDB"""
    user_id: Optional[str] = None  # MongoDB ObjectId as string (optional for email-based tokens)
    email: Optional[str] = None  # Email address for verification
    user_type: Optional[str] = None  # "user" or "admin"
    token: Indexed(str, unique=True)
    is_used: bool = False
    is_revoked: bool = False  # Added for consistency
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    used_at: Optional[datetime] = None
    
    class Settings:
        name = "email_verification_tokens"
        indexes = ["token", "user_id", "email"]
    
    def is_expired(self) -> bool:
        """Check if the token is expired"""
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if the token is valid (not used and not expired)"""
        return not self.is_used and not self.is_expired()

