# File: auth/models.py
"""
MongoDB models using Beanie ODM for auth module
NOTE: This file now uses MongoDB instead of SQLAlchemy
"""

from beanie import Document, Indexed
from pydantic import EmailStr, Field
from datetime import datetime
from typing import Optional

# Admin Model - MongoDB
class Admin(Document):
    """Admin model for MongoDB"""
    email: Indexed(EmailStr, unique=True)
    username: Optional[str] = None
    hashed_password: str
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

# User Model - MongoDB
class User(Document):
    """User model for MongoDB"""
    email: Indexed(EmailStr, unique=True)
    username: str
    hashed_password: str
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

# Common Models - MongoDB
class RefreshToken(Document):
    """Refresh token model for MongoDB"""
    token: Indexed(str, unique=True)
    user_id: int
    user_type: str  # "user" or "admin"
    is_revoked: bool = False
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "refresh_tokens"
        indexes = ["token", "user_id"]

# Email Settings Model - MongoDB
class EmailSettings(Document):
    """Email settings model for MongoDB"""
    setting_name: Indexed(str, unique=True)
    setting_value: str
    description: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None  # Admin ID
    
    class Settings:
        name = "email_settings"
        indexes = ["setting_name"]

# Email Verification OTP Model - MongoDB
class EmailVerificationToken(Document):
    """Email verification OTP model for MongoDB"""
    user_id: str  # MongoDB ObjectId as string
    email: Indexed(str)  # User email for lookup
    otp: str  # 6-digit OTP code
    is_used: bool = False
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    used_at: Optional[datetime] = None
    attempts: int = 0  # Track verification attempts
    
    class Settings:
        name = "email_verification_otps"
        indexes = ["email", "user_id", "otp"]
    
    def is_expired(self) -> bool:
        """Check if the OTP is expired"""
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if the OTP is valid (not used, not expired, and attempts < 5)"""
        return not self.is_used and not self.is_expired() and self.attempts < 5
