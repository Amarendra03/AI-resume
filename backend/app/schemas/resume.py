from pydantic import BaseModel
from typing import Optional, Dict, List, Any
from datetime import datetime

class ResumeCreate(BaseModel):
    title: str
    file_path: str
    file_type: str
    file_size: int
    job_role: str

class ResumeResponse(BaseModel):
    id: str  # MongoDB ObjectId as string
    filename: str
    job_role: str
    overall_score: float
    is_eligible: bool
    candidate_name: str
    analysis_method: str
    scores: Dict[str, Any]
    strengths: List[str]
    missing_keywords: List[str]
    skills_detected: List[str]
    optimized_resume: str
    category_explanations: Dict[str, str]
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True
        populate_by_name = True

class ResumeAnalysisResponse(BaseModel):
    id: str  # MongoDB ObjectId as string
    title: str
    overall_score: float
    analysis_data: Dict[str, Any]
    improvement_suggestions: List[str]
    eligibility: bool
    created_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True

class ResumeAnalysisData(BaseModel):
    overall_score: float
    eligibility: str
    skills_score: float
    experience_score: float
    education_score: float
    formatting_score: float
    skills_assessment: Dict[str, List[str]]
    experience_evaluation: Dict[str, str]
    education_review: Dict[str, str]
    formatting_quality: Dict[str, List[str]]
    improvements: List[str]
    keyword_optimization: Dict[str, List[str]]
    detailed_feedback: str

class ResumeEligibilityCheck(BaseModel):
    resume_id: str  # MongoDB ObjectId as string
    job_role: str
    minimum_score: float = 60.0

class ResumeListResponse(BaseModel):
    resumes: List[ResumeResponse]
    total_count: int
    analyzed_count: int
    eligible_count: int
