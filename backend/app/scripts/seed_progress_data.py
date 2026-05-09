#!/usr/bin/env python3
"""
Script to seed sample progress data for testing the progress tracking system.
This creates sample interviews, resumes, and badges to demonstrate the progress algorithm.
"""

import sys
import os
import json
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the parent directory to the path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.db.base import Base
from app.models.user import User
from app.models.interview import Interview
from app.models.resume import Resume
from app.models.gamification import Badge, UserBadge
from app.core.config import settings

def create_sample_data():
    """Create sample progress data for testing"""
    
    # Create database engine using config
    engine = create_engine(settings.DATABASE_URL)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Check if we have a user to work with
        user = db.query(User).first()
        if not user:
            print("No user found. Please create a user first.")
            return
        
        print(f"Creating sample data for user: {user.email}")
        
        # Create sample interviews with scores
        sample_interviews = [
            {
                "type": "technical",
                "status": "completed",
                "overall_score": 7.5,
                "scores": {
                    "technical_score": 8.0,
                    "problem_solving_score": 7.0,
                    "code_quality_score": 8.5,
                    "communication_score": 7.0,
                    "clarity_score": 7.5,
                    "confidence_score": 7.0,
                    "logic_score": 7.5,
                    "creativity_score": 6.5,
                    "leadership_score": 6.0,
                    "teamwork_score": 7.0,
                    "initiative_score": 6.5
                },
                "created_at": datetime.now() - timedelta(days=30)
            },
            {
                "type": "behavioral",
                "status": "completed",
                "overall_score": 8.0,
                "scores": {
                    "technical_score": 6.5,
                    "problem_solving_score": 8.0,
                    "code_quality_score": 6.0,
                    "communication_score": 8.5,
                    "clarity_score": 8.0,
                    "confidence_score": 8.5,
                    "logic_score": 8.0,
                    "creativity_score": 7.5,
                    "leadership_score": 8.0,
                    "teamwork_score": 8.5,
                    "initiative_score": 8.0
                },
                "created_at": datetime.now() - timedelta(days=25)
            },
            {
                "type": "technical",
                "status": "completed",
                "overall_score": 8.5,
                "scores": {
                    "technical_score": 9.0,
                    "problem_solving_score": 8.5,
                    "code_quality_score": 9.0,
                    "communication_score": 8.0,
                    "clarity_score": 8.5,
                    "confidence_score": 8.0,
                    "logic_score": 8.5,
                    "creativity_score": 8.0,
                    "leadership_score": 7.5,
                    "teamwork_score": 8.0,
                    "initiative_score": 7.5
                },
                "created_at": datetime.now() - timedelta(days=20)
            },
            {
                "type": "behavioral",
                "status": "completed",
                "overall_score": 7.0,
                "scores": {
                    "technical_score": 6.0,
                    "problem_solving_score": 7.5,
                    "code_quality_score": 6.5,
                    "communication_score": 7.5,
                    "clarity_score": 7.0,
                    "confidence_score": 7.0,
                    "logic_score": 7.5,
                    "creativity_score": 7.0,
                    "leadership_score": 7.5,
                    "teamwork_score": 7.0,
                    "initiative_score": 7.5
                },
                "created_at": datetime.now() - timedelta(days=15)
            },
            {
                "type": "technical",
                "status": "completed",
                "overall_score": 9.0,
                "scores": {
                    "technical_score": 9.5,
                    "problem_solving_score": 9.0,
                    "code_quality_score": 9.5,
                    "communication_score": 8.5,
                    "clarity_score": 9.0,
                    "confidence_score": 8.5,
                    "logic_score": 9.0,
                    "creativity_score": 8.5,
                    "leadership_score": 8.0,
                    "teamwork_score": 8.5,
                    "initiative_score": 8.0
                },
                "created_at": datetime.now() - timedelta(days=10)
            },
            {
                "type": "behavioral",
                "status": "completed",
                "overall_score": 8.5,
                "scores": {
                    "technical_score": 7.5,
                    "problem_solving_score": 8.5,
                    "code_quality_score": 7.0,
                    "communication_score": 9.0,
                    "clarity_score": 8.5,
                    "confidence_score": 9.0,
                    "logic_score": 8.5,
                    "creativity_score": 8.0,
                    "leadership_score": 8.5,
                    "teamwork_score": 9.0,
                    "initiative_score": 8.5
                },
                "created_at": datetime.now() - timedelta(days=5)
            }
        ]
        
        # Create interviews
        for interview_data in sample_interviews:
            interview = Interview(
                user_id=user.id,
                interview_type=interview_data["type"],
                status=interview_data["status"],
                overall_score=interview_data["overall_score"],
                technical_score=interview_data["scores"].get("technical_score", 0),
                communication_score=interview_data["scores"].get("communication_score", 0),
                confidence_score=interview_data["scores"].get("confidence_score", 0),
                body_language_score=interview_data["scores"].get("body_language_score", 0),
                created_at=interview_data["created_at"],
                updated_at=interview_data["created_at"]
            )
            db.add(interview)
        
        # Create sample resumes with scores
        sample_resumes = [
            {
                "filename": "resume_v1.pdf",
                "score": 75,
                "feedback": "Good structure, needs more specific achievements",
                "created_at": datetime.now() - timedelta(days=45)
            },
            {
                "filename": "resume_v2.pdf",
                "score": 82,
                "feedback": "Improved achievements section, better formatting",
                "created_at": datetime.now() - timedelta(days=30)
            },
            {
                "filename": "resume_v3.pdf",
                "score": 88,
                "feedback": "Excellent achievements, strong impact statements",
                "created_at": datetime.now() - timedelta(days=15)
            }
        ]
        
        # Create resumes
        for resume_data in sample_resumes:
            resume = Resume(
                user_id=user.id,
                title=resume_data["filename"],
                file_path=f"/uploads/{resume_data['filename']}",
                file_type="pdf",
                file_size=1024000,
                overall_score=resume_data["score"],
                feedback_summary=resume_data["feedback"],
                is_analyzed=True,
                analysis_status="completed",
                created_at=resume_data["created_at"],
                updated_at=resume_data["created_at"]
            )
            db.add(resume)
        
        # Create sample badges
        sample_badges = [
            {"name": "First Interview", "level": "beginner", "description": "Completed your first interview"},
            {"name": "Technical Expert", "level": "intermediate", "description": "Achieved high technical scores"},
            {"name": "Communication Master", "level": "intermediate", "description": "Excellent communication skills"},
            {"name": "Problem Solver", "level": "advanced", "description": "Consistent problem-solving excellence"},
            {"name": "Interview Veteran", "level": "expert", "description": "Completed 5+ interviews"}
        ]
        
        # Create badges
        for badge_data in sample_badges:
            badge = Badge(
                name=badge_data["name"],
                level=badge_data["level"],
                description=badge_data["description"],
                icon="🏆"
            )
            db.add(badge)
        
        db.commit()
        
        # Now assign badges to user
        badges = db.query(Badge).all()
        for i, badge in enumerate(badges[:3]):  # Assign first 3 badges
            user_badge = UserBadge(
                user_id=user.id,
                badge_id=badge.id,
                earned_at=datetime.now() - timedelta(days=20 - i*5)
            )
            db.add(user_badge)
        
        db.commit()
        
        print("✅ Sample progress data created successfully!")
        print(f"   - {len(sample_interviews)} interviews with detailed scores")
        print(f"   - {len(sample_resumes)} resumes with improvement tracking")
        print(f"   - {len(badges)} badges created")
        print(f"   - {len(badges[:3])} badges assigned to user")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
