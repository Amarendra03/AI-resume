import logging
from fastapi import APIRouter, HTTPException, Request, Header, Body
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.services.trends_analysis_service import TrendsAnalysisService
from app.models.interview_mongodb import Interview, InterviewStatus, InterviewType, DifficultyLevel
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
router = APIRouter()
trends_service = TrendsAnalysisService()


class InterviewCreateRequest(BaseModel):
    interview_type: str = "mixed"
    difficulty: str = "beginner"
    duration_minutes: int = 30
    questions_count: int = 5


class InterviewSubmitRequest(BaseModel):
    answers: List[Dict[str, Any]] = Field(default_factory=list)
    overall_score: Optional[float] = 0.0
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    confidence_score: Optional[float] = None
    body_language_score: Optional[float] = None
    duration_seconds: Optional[int] = 0
    job_role: Optional[str] = None
    ai_feedback: Optional[Dict[str, Any]] = None
    facial_expression_analysis: Optional[Dict[str, Any]] = None
    voice_tone_analysis: Optional[Dict[str, Any]] = None
    confidence_indicators: Optional[Dict[str, Any]] = None
    improvement_suggestions: Optional[List[str]] = None
    
    class Config:
        arbitrary_types_allowed = True
        validate_assignment = True


# Session-based authentication (falls back to mock user for dev)
async def get_current_user_temp(request: Request, authorization: str = Header(None)):
    """Get current user from Session header, fallback to mock user"""
    try:
        if authorization and authorization.startswith("Session "):
            session_id = authorization.replace("Session ", "")
            session = request.app.state.active_sessions.get(session_id)
            if session and session.get("user_data"):
                return session["user_data"]
    except Exception:
        pass

    # Fallback mock user
    return {
        "id": "1",
        "email": "test@example.com",
        "username": "testuser"
    }


def _get_user_id(current_user) -> str:
    if isinstance(current_user, dict):
        return str(current_user.get("id"))
    return str(getattr(current_user, "id", "1"))


@router.post("/", tags=["Interview"])
async def create_interview(
    request: Request,
    interview_data: InterviewCreateRequest,
    authorization: str = Header(None)
):
    """
    Create a new interview session
    """
    try:
        user_data = await get_current_user_temp(request, authorization)
        user_id = _get_user_id(user_data)
        
        logger.info(f"Creating interview - Authorization header: {authorization}")
        logger.info(f"User data: {user_data}")
        logger.info(f"Extracted user_id: {user_id}")
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        # Create interview
        interview = Interview(
            user_id=user_id,
            interview_type=InterviewType(interview_data.interview_type),
            difficulty=DifficultyLevel(interview_data.difficulty),
            duration_minutes=interview_data.duration_minutes,
            questions_count=interview_data.questions_count,
            status=InterviewStatus.IN_PROGRESS,
            start_time=datetime.utcnow()
        )
        
        logger.info(f"Interview object created: id={interview.id}, user_id={interview.user_id}")
        
        await interview.insert()
        
        logger.info(f"Interview inserted successfully: {interview.id}")
        
        return {
            "status": "success",
            "interview_id": str(interview.id),
            "user_id": str(interview.user_id),
            "message": "Interview created successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating interview: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to create interview: {str(e)}")


@router.post("/{interview_id}/submit", tags=["Interview"])
async def submit_interview(
    interview_id: str,
    request: Request,
    submission_data: InterviewSubmitRequest,
    authorization: str = Header(None)
):
    """
    Submit interview results and save to database
    """
    try:
        user_data = await get_current_user_temp(request, authorization)
        user_id = _get_user_id(user_data)
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        logger.info(f"Attempting to submit interview {interview_id} for user {user_id}")
        
        # Find interview by ID
        from bson import ObjectId
        interview = None
        
        try:
            # Try to convert to ObjectId
            interview = await Interview.get(ObjectId(interview_id))
            logger.info(f"Found interview by ObjectId: {interview_id}")
        except Exception as e1:
            logger.warning(f"ObjectId lookup failed ({str(e1)}), trying string lookup...")
            try:
                # Fallback to string lookup
                interview = await Interview.find_one(Interview.id == interview_id)
                logger.info(f"Found interview by string ID: {interview_id}")
            except Exception as e2:
                logger.error(f"String lookup also failed: {str(e2)}")
        
        if not interview:
            logger.error(f"Interview not found: {interview_id} for user {user_id}")
            # List all interviews for this user for debugging
            all_interviews = await Interview.find(Interview.user_id == user_id).to_list()
            logger.info(f"Total interviews for user {user_id}: {len(all_interviews)}")
            if all_interviews:
                logger.info(f"User interviews: {[str(i.id) for i in all_interviews[:5]]}")
            raise HTTPException(status_code=404, detail="Interview not found")
        
        # Verify ownership
        if str(interview.user_id) != user_id:
            logger.error(f"Ownership check failed: interview.user_id={interview.user_id}, user_id={user_id}")
            raise HTTPException(status_code=403, detail="Not authorized to submit this interview")
        
        # Update interview with results - handle None values with defaults
        interview.answers = submission_data.answers or []
        interview.overall_score = submission_data.overall_score if submission_data.overall_score is not None else 0.0
        interview.technical_score = submission_data.technical_score if submission_data.technical_score is not None else 0.0
        interview.communication_score = submission_data.communication_score if submission_data.communication_score is not None else 0.0
        interview.confidence_score = submission_data.confidence_score if submission_data.confidence_score is not None else 0.0
        interview.body_language_score = submission_data.body_language_score if submission_data.body_language_score is not None else 0.0
        interview.ai_feedback = submission_data.ai_feedback or {}
        interview.facial_expression_analysis = submission_data.facial_expression_analysis or {}
        interview.voice_tone_analysis = submission_data.voice_tone_analysis or {}
        interview.confidence_indicators = submission_data.confidence_indicators or {}
        interview.improvement_suggestions = submission_data.improvement_suggestions or []
        interview.end_time = datetime.utcnow()
        interview.status = InterviewStatus.COMPLETED
        interview.updated_at = datetime.utcnow()
        
        await interview.save()
        
        logger.info(f"Interview {interview_id} submitted successfully for user {user_id}")
        
        return {
            "status": "success",
            "message": "Interview submitted successfully",
            "interview_id": str(interview.id),
            "overall_score": interview.overall_score
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting interview: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to submit interview: {str(e)}")


@router.get("/", tags=["Interview"])
async def get_user_interviews(
    request: Request,
    authorization: str = Header(None),
    status: str = None,
    limit: int = 10
):
    """
    Get all interviews for the current user
    """
    try:
        user_data = await get_current_user_temp(request, authorization)
        user_id = _get_user_id(user_data)
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        # Build query
        query = {"user_id": user_id}
        if status:
            query["status"] = status
        
        # Fetch interviews
        interviews = await Interview.find(query).limit(limit).to_list()
        
        return {
            "status": "success",
            "count": len(interviews),
            "interviews": [
                {
                    "id": str(interview.id),
                    "interview_type": interview.interview_type,
                    "difficulty": interview.difficulty,
                    "status": interview.status,
                    "overall_score": interview.overall_score,
                    "start_time": interview.start_time.isoformat() if interview.start_time else None,
                    "end_time": interview.end_time.isoformat() if interview.end_time else None,
                    "created_at": interview.created_at.isoformat()
                }
                for interview in interviews
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching interviews: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch interviews: {str(e)}")


@router.get("/trends-analysis", tags=["Analytics"])
async def get_trends_analysis(
    request: Request,
    authorization: str = Header(None)
):
    """
    Get trends analysis for the current user
    Analyzes interview performance over time
    Returns: trend direction, strength, improving areas, weak areas, and summary
    """
    try:
        # Get user from session or request
        user_data = await get_current_user_temp(request, authorization)
        user_id = _get_user_id(user_data)
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        # Get trends analysis (now async)
        # user_id is already a string from MongoDB
        trends_data = await trends_service.get_trends_analysis(user_id)
        
        return {
            "status": "success",
            "data": trends_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in trends analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{interview_id}", tags=["Interview"])
async def get_interview_by_id(
    interview_id: str,
    request: Request,
    authorization: str = Header(None)
):
    """
    Get a single interview by ID (for viewing reports)
    """
    try:
        user_data = await get_current_user_temp(request, authorization)
        user_id = _get_user_id(user_data)

        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

        from bson import ObjectId
        interview = None

        try:
            interview = await Interview.get(ObjectId(interview_id))
        except Exception:
            try:
                interview = await Interview.find_one(Interview.id == interview_id)
            except Exception:
                pass

        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")

        if str(interview.user_id) != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to view this interview")

        return {
            "status": "success",
            "data": {
                "id": str(interview.id),
                "user_id": str(interview.user_id),
                "interview_type": interview.interview_type.value if interview.interview_type else "mixed",
                "difficulty": interview.difficulty.value if interview.difficulty else "intermediate",
                "status": interview.status.value if interview.status else "completed",
                "questions": interview.questions or [],
                "answers": interview.answers or [],
                "overall_score": interview.overall_score or 0,
                "technical_score": interview.technical_score or 0,
                "communication_score": interview.communication_score or 0,
                "confidence_score": interview.confidence_score or 0,
                "body_language_score": interview.body_language_score or 0,
                "ai_feedback": interview.ai_feedback or {},
                "facial_expression_analysis": interview.facial_expression_analysis or {},
                "voice_tone_analysis": interview.voice_tone_analysis or {},
                "confidence_indicators": interview.confidence_indicators or {},
                "improvement_suggestions": interview.improvement_suggestions or [],
                "duration_minutes": interview.duration_minutes or 0,
                "start_time": interview.start_time.isoformat() if interview.start_time else None,
                "end_time": interview.end_time.isoformat() if interview.end_time else None,
                "created_at": interview.created_at.isoformat() if interview.created_at else None
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching interview {interview_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch interview: {str(e)}")
