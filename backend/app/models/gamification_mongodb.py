"""
MongoDB Gamification models using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional, List, Dict, Any

class Badge(Document):
    """Badge model for MongoDB"""
    name: str
    description: Optional[str] = None
    level: str = "beginner"  # beginner, intermediate, advanced, expert
    icon: Optional[str] = None
    points_required: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "badges"
        indexes = ["level", "points_required"]

class UserBadge(Document):
    """User badge association model for MongoDB"""
    user_id: int
    badge_id: int
    earned_at: datetime = Field(default_factory=datetime.utcnow)
    points_earned: int = 0
    
    class Settings:
        name = "user_badges"
        indexes = ["user_id", "badge_id"]

class Achievement(Document):
    """Achievement model for MongoDB"""
    name: str
    description: Optional[str] = None
    type: str  # interview, resume, streak, etc.
    criteria: Optional[str] = None  # JSON string for criteria
    points_reward: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "achievements"
        indexes = ["type"]

class UserAchievement(Document):
    """User achievement association model for MongoDB"""
    user_id: int
    achievement_id: int
    earned_at: datetime = Field(default_factory=datetime.utcnow)
    progress: int = 100  # Progress percentage towards achievement
    
    class Settings:
        name = "user_achievements"
        indexes = ["user_id", "achievement_id"]

class UserProgress(Document):
    """User progress tracking model for MongoDB"""
    user_id: int
    total_interviews: int = 0
    total_resumes: int = 0
    total_points: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    level: str = "beginner"
    last_activity: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "user_progress"
        indexes = ["user_id"]

