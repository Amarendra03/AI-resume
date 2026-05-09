"""
MongoDB Interview models using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class InterviewStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

class InterviewType(str, Enum):
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    MIXED = "mixed"
    CONFIDENCE_BOOSTER = "confidence_booster"

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Interview(Document):
    """Interview model for MongoDB"""
    user_id: str  # Changed from int to str for MongoDB ObjectId compatibility
    
    # Interview Configuration
    interview_type: InterviewType = InterviewType.MIXED
    difficulty: DifficultyLevel = DifficultyLevel.BEGINNER
    duration_minutes: int = 30
    questions_count: int = 5
    
    # Interview Content
    questions: Optional[List[Dict[str, Any]]] = None
    answers: Optional[List[Dict[str, Any]]] = None
    ai_feedback: Optional[Dict[str, Any]] = None
    
    # Performance Metrics
    overall_score: Optional[float] = None
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    confidence_score: Optional[float] = None
    body_language_score: Optional[float] = None
    
    # AI Analysis Results
    facial_expression_analysis: Optional[Dict[str, Any]] = None
    voice_tone_analysis: Optional[Dict[str, Any]] = None
    confidence_indicators: Optional[Dict[str, Any]] = None
    improvement_suggestions: Optional[List[str]] = None
    
    # Interview Flow
    current_question: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: InterviewStatus = InterviewStatus.PENDING
    
    # Scheduling
    scheduled_at: Optional[datetime] = None
    reminder_sent: bool = False
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "interviews"
        indexes = ["user_id", "status", "interview_type"]

class InterviewQuestion(Document):
    """Interview question model for MongoDB"""
    interview_id: str  # Changed from int to str for MongoDB ObjectId compatibility
    question_text: str
    question_type: str  # technical, behavioral, confidence
    difficulty: str
    category: Optional[str] = None
    expected_answer: Optional[str] = None
    points: int = 1
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "interview_questions"
        indexes = ["interview_id"]

class InterviewSession(Document):
    """Interview session model for MongoDB"""
    interview_id: str  # Changed from int to str for MongoDB ObjectId compatibility
    session_data: Optional[Dict[str, Any]] = None
    current_question_index: int = 0
    session_state: str = "active"
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    class Settings:
        name = "interview_sessions"
        indexes = ["interview_id"]

