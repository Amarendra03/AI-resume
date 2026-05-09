import os
import logging
import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
# MongoDB - No SQLAlchemy Session needed
# from sqlalchemy.orm import Session  # Deprecated
# from app.db.session import get_db  # Deprecated - MongoDB uses Beanie directly
from app.models.user_mongodb import User
from app.models.resume_mongodb import Resume
from app.schemas.resume import ResumeCreate, ResumeResponse, ResumeAnalysisResponse
from app.services.auth_service import AuthService
from app.core.config import settings
from datetime import datetime
from app.schemas.resume import ResumeListResponse
import io
import sys
import os

# Import session-based authentication - avoid circular import
from fastapi import Header, HTTPException, Request
from typing import Dict, Optional

logger = logging.getLogger(__name__)
router = APIRouter()

# Session management is handled via request.app.state.active_sessions
# No need for module-level active_sessions variable

def get_session(request: Request, session_id: str) -> Optional[Dict]:
    """Get session data"""
    print(f"🔍 Resume Router: Checking session {session_id}")
    print(f"🔍 Resume Router: Active sessions: {list(request.app.state.active_sessions.keys())}")
    if session_id in request.app.state.active_sessions:
        session = request.app.state.active_sessions[session_id]
        print(f"✅ Resume Router: Session found!")
        return session
    print(f"❌ Resume Router: Session not found!")
    return None

def get_current_user_from_session_header(request: Request, authorization: str = Header(None)) -> dict:
    """Get current user from session ID in Authorization header"""
    print(f"🔍 Resume Router Session Auth: Authorization header: {authorization}")
    if not authorization or not authorization.startswith("Session "):
        print("❌ Resume Router Session Auth: No valid authorization header")
        raise HTTPException(status_code=401, detail="Session ID required in Authorization header")
    
    session_id = authorization.replace("Session ", "")
    print(f"🔍 Resume Router Session Auth: Extracted session ID: {session_id}")
    session = get_session(request, session_id)
    if not session:
        print(f"❌ Resume Router Session Auth: Session not found for ID: {session_id}")
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    print(f"✅ Resume Router Session Auth: Session found for user: {session['user_data'].get('email', 'unknown')}")
    return session["user_data"]

async def _read_file_content(file: UploadFile) -> str:
    """Read and extract text content from uploaded file"""
    try:
        content = await file.read()
        
        if file.content_type == 'text/plain':
            return content.decode('utf-8')
        elif file.content_type == 'application/pdf':
            import PyPDF2
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        elif file.content_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword']:
            import docx
            doc = docx.Document(io.BytesIO(content))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        else:
            raise ValueError(f"Unsupported file type: {file.content_type}")
            
    except Exception as e:
        logger.error(f"Error reading file content: {e}")
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

@router.options("/upload")
async def options_upload():
    """Handle CORS preflight requests for resume upload"""
    return {"message": "OK"}

@router.post("/upload", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    job_role: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """
    Upload and analyze resume with enhanced AI analysis
    
    Returns comprehensive analysis with 60% threshold logic:
    - If score >= 60%: Eligible for interview
    - If score < 60%: Improvement suggestions provided
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.doc', '.docx', '.txt')):
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF, DOC, DOCX, or TXT files.")
        
        # Analyze resume with Hugging Face API first, fallback if needed
        try:
            print("🚀 Starting Google AI-powered resume analysis...")
            
            # Read file content
            file_content = await _read_file_content(file)
            
            # Import service and convert file content to text
            from app.services.google_ai_resume_service import GoogleAIResumeService
            google_ai_service = GoogleAIResumeService()
            resume_text = google_ai_service._extract_text_from_content(file_content, file.filename)
            resume_text = resume_text.replace('\x00', '').replace('\0', '')
            
            # Try Google AI API first
            try:
                analysis_result = await google_ai_service.analyze_resume(resume_text, job_role)
                
                if analysis_result and 'overall_score' in analysis_result:
                    print(f"✅ Google AI analysis completed successfully - Score: {analysis_result['overall_score']}%")
                else:
                    raise Exception("Google AI returned invalid results")
                    
            except Exception as google_error:
                print(f"⚠️ Google AI failed: {str(google_error)}")
                print("🔄 Falling back to local analysis...")
                
                # Fallback to local analysis
                from app.services.fallback_resume_analyzer import FallbackResumeAnalyzer
                fallback_analyzer = FallbackResumeAnalyzer()
                analysis_result = fallback_analyzer.analyze_resume(resume_text, job_role)
                
                print(f"✅ Fallback analysis completed successfully - Score: {analysis_result['overall_score']}%")
            
            # Validate analysis results
            if not analysis_result or 'overall_score' not in analysis_result:
                raise HTTPException(status_code=500, detail="Resume analysis failed to return valid results")
            
            # Save resume to database
            resume_data = {
                'title': file.filename,
                'file_path': f"uploads/resumes/{file.filename}",
                'file_type': file.content_type,
                'file_size': file.size,
                'overall_score': analysis_result['overall_score'],
                'is_analyzed': True,
                'analysis_status': 'completed',
                'user_id': int(current_user['id']),
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            # Create resume record (MongoDB)
            resume = Resume(**resume_data)
            await resume.insert()
            
            # Prepare response with all required fields
            # Ensure skills_detected is in the correct format for frontend
            skills_detected = analysis_result.get('skills_detected', {})
            if isinstance(skills_detected, list):
                # Convert list to object format
                skills_detected = {
                    'technical': skills_detected,
                    'soft': []
                }
            elif not isinstance(skills_detected, dict):
                # Fallback if skills_detected is not in expected format
                skills_detected = {
                    'technical': analysis_result.get('key_skills', []),
                    'soft': []
                }
            
            response_data = {
                'id': str(resume.id),
                'filename': file.filename,
                'job_role': job_role or "Software Engineer",
                'overall_score': analysis_result['overall_score'],
                'is_eligible': analysis_result.get('is_eligible', False),
                'candidate_name': analysis_result.get('candidate_name', 'Unknown'),
                'analysis_method': analysis_result.get('analysis_method', 'unknown'),
                'scores': analysis_result.get('scores', {}),
                'strengths': analysis_result.get('key_strengths', analysis_result.get('strengths', [])),
                'missing_keywords': analysis_result.get('missing_keywords', analysis_result.get('improvements', [])),
                'skills_detected': skills_detected,
                'optimized_resume': analysis_result.get('optimized_resume', ''),
                'category_explanations': analysis_result.get('category_explanations', {}),
                'created_at': resume.created_at.isoformat() if resume.created_at else None,
                'updated_at': resume.updated_at.isoformat() if resume.updated_at else None
            }
            
            return ResumeResponse(**response_data)
            
        except Exception as e:
            logger.error(f"Resume analysis error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in upload_resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/list", response_model=ResumeListResponse)
async def list_resumes(
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """List all resumes for the current user"""
    try:
        # Get all resumes for the user (MongoDB)
        resumes = await Resume.find(Resume.user_id == int(current_user['id'])).to_list()
        
        # Convert to response format
        resume_list = []
        for resume in resumes:
            resume_list.append({
                "id": str(resume.id),
                "filename": resume.title,
                "job_role": "Software Engineer",  # Default since we don't store this separately
                "overall_score": resume.overall_score,
                "is_eligible": resume.overall_score >= 60 if resume.overall_score else False,
                "analysis_method": "ai_analysis",
                "created_at": resume.created_at.isoformat() if resume.created_at else None,
                "updated_at": resume.updated_at.isoformat() if resume.updated_at else None
            })
        
        return ResumeListResponse(
            resumes=resume_list,
            total_count=len(resume_list),
            message="Resumes retrieved successfully"
        )
        
    except Exception as e:
        logger.error(f"Error listing resumes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list resumes: {str(e)}")

@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Get a specific resume by ID"""
    try:
        resume = await Resume.find_one(
            Resume.id == resume_id,
            Resume.user_id == int(current_user['id'])
        )
        
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return ResumeResponse(
            id=str(resume.id),
            filename=resume.title,
            job_role="Software Engineer",
            overall_score=resume.overall_score,
            is_eligible=resume.overall_score >= 60 if resume.overall_score else False,
            candidate_name="Unknown",
            analysis_method="ai_analysis",
            scores={},
            strengths=[],
            missing_keywords=[],
            skills_detected=[],
            optimized_resume="",
            category_explanations={},
            created_at=resume.created_at.isoformat() if resume.created_at else None,
            updated_at=resume.updated_at.isoformat() if resume.updated_at else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get resume: {str(e)}")

@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Delete a resume"""
    try:
        resume = await Resume.find_one(
            Resume.id == resume_id,
            Resume.user_id == int(current_user['id'])
        )
        
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        await resume.delete()
        
        return {"message": "Resume deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete resume: {str(e)}")

@router.get("/", response_model=List[dict])
async def get_user_resumes(
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """
    Get all resumes for the current user
    """
    try:
        # Get resumes from database (MongoDB)
        resumes = await Resume.find(Resume.user_id == int(current_user['id'])).to_list()
        
        result = []
        for resume in resumes:
            resume_data = {
                'id': str(resume.id),
                'title': resume.title,
                'file_path': resume.file_path,
                'file_type': resume.file_type,
                'file_size': resume.file_size,
                'overall_score': resume.overall_score,
                'is_analyzed': resume.is_analyzed,
                'analysis_status': resume.analysis_status,
                'created_at': resume.created_at.isoformat() if resume.created_at else None,
                'updated_at': resume.updated_at.isoformat() if resume.updated_at else None
            }
            result.append(resume_data)
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting user resumes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get resumes: {str(e)}")

@router.post("/analyze-comprehensive")
async def analyze_resume_comprehensive(
    file: UploadFile = File(...),
    job_role: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Comprehensive ChatGPT-like resume analysis with detailed ATS report and optimized resume"""
    try:
        print("🚀 Starting Comprehensive ChatGPT-like Resume Analysis...")
        
        # Read file content
        file_content = await _read_file_content(file)
        
        # Try Google AI API first
        try:
            from app.services.google_ai_resume_service import GoogleAIResumeService
            google_ai_service = GoogleAIResumeService()
            resume_text = google_ai_service._extract_text_from_content(file_content, file.filename)
            resume_text = resume_text.replace('\x00', '').replace('\0', '')
            analysis_result = await google_ai_service.analyze_resume(resume_text, job_role)
            
            if analysis_result and 'overall_score' in analysis_result:
                print(f"✅ Google AI analysis completed successfully - Score: {analysis_result['overall_score']}%")
            else:
                raise Exception("Google AI returned invalid results")
                
        except Exception as google_error:
            print(f"⚠️ Google AI failed: {str(google_error)}")
            print("🔄 Falling back to local analysis...")
            
            # Fallback to local analysis
            from app.services.fallback_resume_analyzer import FallbackResumeAnalyzer
            fallback_analyzer = FallbackResumeAnalyzer()
            analysis_result = fallback_analyzer.analyze_resume(file_content, job_role)
            
            print(f"✅ Fallback analysis completed successfully - Score: {analysis_result['overall_score']}%")
        
        # Format the response in ChatGPT-like structure
        comprehensive_response = {
            "📊 Score Breakdown Table": {
                "Technical Skills": f"{analysis_result['scores']['technical_skills']}%",
                "Content Quality": f"{analysis_result['scores']['content_quality']}%",
                "ATS Optimization": f"{analysis_result['scores']['ats_optimization']}%",
                "Experience Depth": f"{analysis_result['scores']['experience_depth']}%",
                "Education Quality": f"{analysis_result['scores']['education_quality']}%",
                "Formatting": f"{analysis_result['scores']['formatting']}%",
                "Overall Score": f"{analysis_result['overall_score']}%"
            },
            "💪 Key Strengths": analysis_result.get('strengths', []),
            "🔑 Missing Keywords": analysis_result.get('missing_keywords', []),
            "🛠 Skills Detected": analysis_result.get('skills_detected', []),
            "📝 Optimized Resume": analysis_result.get('optimized_resume', ''),
            "📖 Category Explanations": analysis_result.get('category_explanations', {}),
            "analysis_metadata": {
                "candidate_name": analysis_result.get('candidate_name', 'Unknown'),
                "job_role": analysis_result.get('job_role', job_role or 'Software Engineer'),
                "analysis_method": analysis_result.get('analysis_method', 'unknown'),
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        return comprehensive_response
        
    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Comprehensive analysis failed: {str(e)}")
