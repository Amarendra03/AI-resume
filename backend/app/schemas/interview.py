from pydantic import BaseModel
from typing import Optional, Dict, List, Any
from datetime import datetime
from app.models.interview_mongodb import InterviewType, InterviewStatus

class InterviewCreate(BaseModel):
    job_role: str
    resume_id: Optional[str] = None  # MongoDB ObjectId as string

class InterviewResponse(BaseModel):
    id: str  # MongoDB ObjectId as string
    user_id: str  # MongoDB ObjectId as string
    interview_type: InterviewType
    status: InterviewStatus
    overall_score: float
    technical_score: float
    communication_score: float
    confidence_score: float
    body_language_score: float
    feedback_summary: str
    job_role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True

class InterviewSessionResponse(BaseModel):
    interview_id: str  # MongoDB ObjectId as string
    job_role: str
    questions: Dict[str, List[str]]
    total_questions: int
    estimated_duration: str
    current_question: int
    status: str

class InterviewAnswer(BaseModel):
    question_index: int
    answer_text: str
    question_type: str = "technical"  # "technical" or "hr"

class InterviewEvaluation(BaseModel):
    score: float
    feedback: str
    strengths: List[str]
    areas_for_improvement: List[str]
    technical_accuracy: float
    communication_clarity: float
    confidence_level: float

class InterviewReport(BaseModel):
    interview_id: str  # MongoDB ObjectId as string
    job_role: str
    overall_score: float
    technical_score: float
    communication_score: float
    confidence_score: float
    body_language_score: float
    feedback_summary: str
    detailed_analysis: Dict[str, Any]
    answers: List[Dict[str, Any]]
    recommendation: str
    recommendation_reason: str
    created_at: datetime
    completed_at: datetime

class InterviewStatusResponse(BaseModel):
    interview_id: str  # MongoDB ObjectId as string
    status: InterviewStatus
    current_question: int
    total_questions: int
    answers_submitted: int
    job_role: str
    estimated_duration: str

class InterviewQuestion(BaseModel):
    question: str
    question_type: str
    category: str

class InterviewSession(BaseModel):
    session_id: str
    job_role: str
    questions: List[InterviewQuestion]
    start_time: datetime
    status: str

class InterviewResultsResponse(BaseModel):
    interview_id: str  # MongoDB ObjectId as string
    job_role: str
    overall_score: float
    technical_score: float
    communication_score: float
    confidence_score: float
    body_language_score: float
    feedback_summary: str
    detailed_analysis: Dict[str, Any]
    answers: List[Dict[str, Any]]
    recommendation: str
    recommendation_reason: str
    created_at: datetime
    completed_at: datetime

class InterviewSubmitRequest(BaseModel):
    answers: Optional[List[Dict[str, Any]]] = []
    job_role: Optional[str] = ""
    duration_seconds: Optional[int] = 0
    overall_score: Optional[float] = None
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    confidence_score: Optional[float] = None
    body_language_score: Optional[float] = None
    ai_feedback: Optional[Dict[str, Any]] = None
    facial_expression_analysis: Optional[Dict[str, Any]] = None
    voice_tone_analysis: Optional[Dict[str, Any]] = None
    confidence_indicators: Optional[Dict[str, Any]] = None
    improvement_suggestions: Optional[List[str]] = None
    
    class Config:
        # Allow arbitrary types and be more lenient
        arbitrary_types_allowed = True
        # Coerce types when possible
        validate_assignment = True
