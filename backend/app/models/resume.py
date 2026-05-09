from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    Text,
    Float,
    ForeignKey,
    BigInteger,
    JSON,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

# Import Base from base.py
from app.db.base import Base
import app.models  # <-- ensures all models are registered
from app.models.user_mongodb import User


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    title = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, doc, docx
    file_size = Column(BigInteger, nullable=False)
    job_role = Column(String, nullable=True)  # Job role for which resume was analyzed

    # AI Analysis Results
    overall_score = Column(Float, nullable=True)
    content_score = Column(Float, nullable=True)
    format_score = Column(Float, nullable=True)
    skills_score = Column(Float, nullable=True)
    experience_score = Column(Float, nullable=True)
    education_score = Column(Float, nullable=True)

    # Detailed Analysis
    extracted_text = Column(Text, nullable=True)
    skills_detected = Column(JSON, nullable=True)   # List of detected skills
    experience_years = Column(Float, nullable=True)
    education_level = Column(String, nullable=True)
    job_titles = Column(JSON, nullable=True)        # List of job titles
    companies = Column(JSON, nullable=True)         # List of companies

    # Feedback and Improvements
    feedback_summary = Column(Text, nullable=True)
    improvement_suggestions = Column(JSON, nullable=True)  # Suggestions list
    strengths = Column(JSON, nullable=True)                # Strengths list
    weaknesses = Column(JSON, nullable=True)               # Weaknesses list
    keyword_matches = Column(JSON, nullable=True)          # Matching keywords

    # ATS Optimization
    ats_score = Column(Float, nullable=True)
    ats_feedback = Column(Text, nullable=True)
    missing_keywords = Column(JSON, nullable=True)

    # Status
    is_analyzed = Column(Boolean, default=False, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    analysis_status = Column(String, default="pending", nullable=False)  
    # pending, processing, completed, failed

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    analyzed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User")
