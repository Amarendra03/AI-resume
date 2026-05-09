from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Recommendation(BaseModel):
    type: str  # 'skill', 'practice', 'resume', 'interview'
    title: str
    description: str
    priority: str  # 'high', 'medium', 'low'
    action_url: Optional[str] = None
    estimated_time: Optional[str] = None

class PerformanceTrend(BaseModel):
    skill: str
    trend: str  # 'up', 'down', 'stable'
    percentage: float
    color: str
    confidence: float

class SkillGap(BaseModel):
    skill: str
    gap: float  # percentage gap
    priority: str  # 'high', 'medium', 'low'
    improvement_suggestions: List[str]

class AIInsightsResponse(BaseModel):
    recommendations: List[Recommendation]
    performance_trends: List[PerformanceTrend]
    skill_gaps: List[SkillGap]
    next_steps: List[str]
    ai_score: float
    confidence_level: str  # 'high', 'medium', 'low'
    improvement_areas: List[str]
    generated_at: datetime
    user_id: str  # MongoDB ObjectId as string

class PerformanceAnalysis(BaseModel):
    overall_score: float
    technical_score: float
    communication_score: float
    confidence_score: float
    areas_of_strength: List[str]
    areas_for_improvement: List[str]
    detailed_feedback: str
    suggested_resources: List[str]

class PredictionResponse(BaseModel):
    interview_success_probability: float
    next_interview_score_prediction: float
    skill_improvement_timeline: dict
    recommended_job_roles: List[str]
    confidence_level: str
