from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class CommunityPost(Base):
    __tablename__ = "community_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    post_type = Column(String, nullable=False)  # tip, experience, question, success_story
    category = Column(String, nullable=False)  # interview, resume, confidence, general
    tags = Column(JSON, nullable=True)  # Array of tags
    is_anonymous = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=True)
    
    # Engagement metrics
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    shares_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    comments = relationship("CommunityComment", cascade="all, delete-orphan")
    likes = relationship("PostLike", cascade="all, delete-orphan")

class CommunityComment(Base):
    __tablename__ = "community_comments"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    parent_comment_id = Column(Integer, ForeignKey("community_comments.id"), nullable=True)  # For nested comments
    is_anonymous = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=True)
    
    # Engagement metrics
    likes_count = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    post = relationship("CommunityPost")
    user = relationship("User")
    parent_comment = relationship("CommunityComment", remote_side=[id])
    replies = relationship("CommunityComment")

class PostLike(Base):
    __tablename__ = "post_likes"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    post = relationship("CommunityPost")
    user = relationship("User")

class StudyPlan(Base):
    __tablename__ = "study_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    goal = Column(String, nullable=False)  # improve_interview, enhance_resume, boost_confidence
    difficulty_level = Column(String, nullable=False)  # beginner, intermediate, advanced
    duration_weeks = Column(Integer, nullable=False)
    
    # Plan structure
    modules = Column(JSON, nullable=True)  # Array of study modules
    milestones = Column(JSON, nullable=True)  # Array of milestones
    resources = Column(JSON, nullable=True)  # Array of learning resources
    
    # Progress tracking
    current_module = Column(Integer, default=0)
    completed_modules = Column(JSON, nullable=True)
    progress_percentage = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    is_completed = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User")

class StudyModule(Base):
    __tablename__ = "study_modules"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=False)  # interview, resume, confidence, technical
    difficulty_level = Column(String, nullable=False)
    estimated_hours = Column(Integer, nullable=False)
    content = Column(JSON, nullable=True)  # Module content structure
    resources = Column(JSON, nullable=True)  # Learning resources
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class UserStudyProgress(Base):
    __tablename__ = "user_study_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("study_modules.id"), nullable=False)
    study_plan_id = Column(Integer, ForeignKey("study_plans.id"), nullable=True)
    
    progress_percentage = Column(Float, default=0.0)
    time_spent_minutes = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    module = relationship("StudyModule")
    study_plan = relationship("StudyPlan")

class Community(Base):
    __tablename__ = "communities"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
