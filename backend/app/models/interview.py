from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float, JSON, Enum
from sqlalchemy.orm import relationship
from app.db.base import Base  # Use same Base as User model
from sqlalchemy.sql import func
import enum

class InterviewStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

class InterviewType(str, enum.Enum):
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    MIXED = "mixed"
    CONFIDENCE_BOOSTER = "confidence_booster"

class DifficultyLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Interview(Base):
    __tablename__ = "interviews"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Interview Configuration
    interview_type = Column(Enum(InterviewType), nullable=False, default=InterviewType.MIXED)
    difficulty = Column(Enum(DifficultyLevel), nullable=False, default=DifficultyLevel.BEGINNER)
    duration_minutes = Column(Integer, default=30)
    questions_count = Column(Integer, default=5)
    
    # Interview Content
    questions = Column(JSON, nullable=True)  # Array of question objects
    answers = Column(JSON, nullable=True)    # Array of user answers
    ai_feedback = Column(JSON, nullable=True)  # AI-generated feedback
    
    # Performance Metrics
    overall_score = Column(Float, nullable=True)
    technical_score = Column(Float, nullable=True)
    communication_score = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    body_language_score = Column(Float, nullable=True)
    
    # AI Analysis Results
    facial_expression_analysis = Column(JSON, nullable=True)
    voice_tone_analysis = Column(JSON, nullable=True)
    confidence_indicators = Column(JSON, nullable=True)
    improvement_suggestions = Column(JSON, nullable=True)
    
    # Interview Flow
    current_question = Column(Integer, default=0)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(InterviewStatus), default=InterviewStatus.PENDING)
    
    # Scheduling
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    reminder_sent = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User")

class InterviewQuestion(Base):
    __tablename__ = "interview_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String, nullable=False)  # technical, behavioral, confidence
    difficulty = Column(String, nullable=False)
    category = Column(String, nullable=True)
    expected_answer = Column(Text, nullable=True)
    points = Column(Integer, default=1)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    interview = relationship("Interview")

class InterviewSession(Base):
    __tablename__ = "interview_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    session_data = Column(JSON, nullable=True)
    current_question_index = Column(Integer, default=0)
    session_state = Column(String, default="active")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
