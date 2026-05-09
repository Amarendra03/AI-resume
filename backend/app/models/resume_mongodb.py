"""
MongoDB Resume model using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional, List, Dict, Any

class Resume(Document):
    """Resume model for MongoDB"""
    user_id: str  # MongoDB ObjectId as string
    title: str
    file_path: str
    file_type: str  # pdf, doc, docx
    file_size: int
    job_role: Optional[str] = None

    # AI Analysis Results
    overall_score: Optional[float] = None
    content_score: Optional[float] = None
    format_score: Optional[float] = None
    skills_score: Optional[float] = None
    experience_score: Optional[float] = None
    education_score: Optional[float] = None

    # Detailed Analysis
    extracted_text: Optional[str] = None
    skills_detected: Optional[List[str]] = None
    experience_years: Optional[float] = None
    education_level: Optional[str] = None
    job_titles: Optional[List[str]] = None
    companies: Optional[List[str]] = None

    # Feedback and Improvements
    feedback_summary: Optional[str] = None
    improvement_suggestions: Optional[List[str]] = None
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    keyword_matches: Optional[List[str]] = None

    # ATS Optimization
    ats_score: Optional[float] = None
    ats_feedback: Optional[str] = None
    missing_keywords: Optional[List[str]] = None

    # Status
    is_analyzed: bool = False
    is_primary: bool = False
    analysis_status: str = "pending"  # pending, processing, completed, failed

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    analyzed_at: Optional[datetime] = None
    
    class Settings:
        name = "resumes"
        indexes = ["user_id", "is_analyzed", "analysis_status"]

