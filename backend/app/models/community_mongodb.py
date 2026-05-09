"""
MongoDB Community models using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional, List, Dict, Any

class Post(Document):
    """Community post model for MongoDB"""
    user_id: int
    title: str
    content: str
    post_type: str  # tip, experience, question, success_story
    category: str  # interview, resume, confidence, general
    tags: Optional[List[str]] = None
    is_anonymous: bool = False
    is_featured: bool = False
    is_approved: bool = True
    
    # Engagement metrics
    likes_count: int = 0
    comments_count: int = 0
    views_count: int = 0
    shares_count: int = 0
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "community_posts"
        indexes = ["user_id", "post_type", "category", "is_approved"]

class Comment(Document):
    """Community comment model for MongoDB"""
    post_id: int
    user_id: int
    content: str
    parent_comment_id: Optional[int] = None  # For nested comments
    is_anonymous: bool = False
    is_approved: bool = True
    
    # Engagement metrics
    likes_count: int = 0
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "community_comments"
        indexes = ["post_id", "user_id", "parent_comment_id"]

