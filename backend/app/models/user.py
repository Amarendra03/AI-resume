# DEPRECATED: This file uses SQLAlchemy. Use user_mongodb.py instead
# MongoDB models are in user_mongodb.py
from app.models.user_mongodb import User as _User

# Re-export for backward compatibility
User = _User

# Old SQLAlchemy code commented out:
# from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, Float
# from sqlalchemy.orm import relationship
# from sqlalchemy.sql import func
# from app.db.base import Base  # Deprecated - MongoDB uses Beanie
# from passlib.context import CryptContext
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    profile_picture = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    location = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    skills = Column(JSON, nullable=True)
    experience_level = Column(String, nullable=True)
    current_role = Column(String, nullable=True)
    company = Column(String, nullable=True)
    years_of_experience = Column(Float, nullable=True)
    education = Column(JSON, nullable=True)
    social_links = Column(JSON, nullable=True)
    
    # Gamification
    total_points = Column(Integer, default=0)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    level = Column(String, default="beginner")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    badges = relationship("UserBadge", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")

    # Password methods
    def verify_password(self, plain_password: str) -> bool:
        from app.core.security import verify_password
        return verify_password(plain_password, self.hashed_password)

    def set_password(self, plain_password: str):
        from app.core.security import hash_password
        self.hashed_password = hash_password(plain_password)
