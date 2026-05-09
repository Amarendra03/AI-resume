from typing import Optional, Dict, Any, List
from app.models.user_mongodb import User
from app.models.resume_mongodb import Resume
from app.models.interview_mongodb import Interview
from app.models.report import Report
from app.schemas.user import UserUpdate, UserProfileUpdate, PasswordChange
from app.core.security import verify_password, hash_password
from fastapi import HTTPException, status
import logging
from app.models.interview_mongodb import InterviewStatus

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self):
        pass
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        try:
            return db.query(User).filter(User.id == user_id).first()
        except Exception as e:
            logger.error(f"Error getting user by ID: {str(e)}")
            return None
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            return db.query(User).filter(User.email == email).first()
        except Exception as e:
            logger.error(f"Error getting user by email: {str(e)}")
            return None
    
    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            return db.query(User).filter(User.username == username).first()
        except Exception as e:
            logger.error(f"Error getting user by username: {str(e)}")
            return None
    
    def update_user_profile(self, db: Session, user_id: int, profile_data: UserProfileUpdate) -> Optional[User]:
        """Update user profile information"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update only provided fields
            update_data = profile_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(user, field, value)
            
            user.updated_at = func.now()
            db.commit()
            db.refresh(user)
            
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating user profile: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user profile"
            )
    
    def change_password(self, db: Session, user_id: int, password_data: PasswordChange) -> bool:
        """Change user password"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Verify current password
            if not user.verify_password(password_data.current_password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Current password is incorrect"
                )
            
            # Check if new passwords match
            if password_data.new_password != password_data.confirm_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="New passwords do not match"
                )
            
            # Update password
            user.set_password(password_data.new_password)
            user.updated_at = func.now()
            db.commit()
            
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Error changing password: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to change password"
            )
    
    def get_user_dashboard(self, db: Session, user_id: int) -> Dict[str, Any]:
        """Get comprehensive user dashboard data"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Get user statistics
            stats = self._get_user_stats(db, user_id)
            logger.info(f"📊 Dashboard stats for user {user_id}: {stats}")
            
            # Get recent activities
            recent_activities = self._get_recent_activities(db, user_id)
            logger.info(f"📊 Dashboard recent_activities for user {user_id}: {len(recent_activities)} items")
            
            # Get upcoming interviews
            upcoming_interviews = self._get_upcoming_interviews(db, user_id)
            logger.info(f"📊 Dashboard upcoming_interviews for user {user_id}: {len(upcoming_interviews)} items")
            
            # Get latest resume score
            resume_score = self._get_latest_resume_score(db, user_id)
            logger.info(f"📊 Dashboard resume_score for user {user_id}: {resume_score}")
            
            # Get confidence score
            confidence_score = self._get_confidence_score(db, user_id)
            logger.info(f"📊 Dashboard confidence_score for user {user_id}: {confidence_score}")
            
            dashboard_data = {
                "user": user,
                "stats": stats,
                "recent_activities": recent_activities,
                "upcoming_interviews": upcoming_interviews,
                "resume_score": resume_score,
                "confidence_score": confidence_score
            }
            
            logger.info(f"📊 Final dashboard data keys: {list(dashboard_data.keys())}")
            logger.info(f"📊 Final dashboard stats: {dashboard_data['stats']}")
            
            return dashboard_data
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting user dashboard: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get user dashboard"
            )
    
    def _get_user_stats(self, db: Session, user_id: int) -> Dict[str, Any]:
        """Get user statistics"""
        try:
            # Count resumes
            resume_count = db.query(Resume).filter(Resume.user_id == user_id).count()
            
            # Count interviews
            interview_count = db.query(Interview).filter(Interview.user_id == user_id).count()
            
            # Count completed interviews - use proper enum comparison
            completed_interviews = db.query(Interview).filter(
                Interview.user_id == user_id,
                Interview.status == InterviewStatus.COMPLETED
            ).count()
            
            # Get total points and level
            user = self.get_user_by_id(db, user_id)
            total_points = user.total_points if user else 0
            level = user.level if user else "beginner"
            
            stats = {
                "resume_count": resume_count,
                "interview_count": interview_count,
                "completed_interviews": completed_interviews,
                "total_points": total_points,
                "level": level,
                "current_streak": user.current_streak if user else 0,
                "longest_streak": user.longest_streak if user else 0
            }
            
            logger.info(f"📊 Computed stats for user {user_id}: {stats}")
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting user stats: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            return {
                "resume_count": 0,
                "interview_count": 0,
                "completed_interviews": 0,
                "total_points": 0,
                "level": "beginner",
                "current_streak": 0,
                "longest_streak": 0
            }
    
    def _get_recent_activities(self, db: Session, user_id: int) -> List[Dict[str, Any]]:
        """Get recent user activities"""
        try:
            activities = []
            
            # Get recent resumes
            recent_resumes = db.query(Resume).filter(
                Resume.user_id == user_id
            ).order_by(desc(Resume.created_at)).limit(5).all()
            
            for resume in recent_resumes:
                activities.append({
                    "type": "resume_upload",
                    "title": f"Resume uploaded: {resume.title or 'Untitled'}",
                    "timestamp": resume.created_at,
                    "score": resume.overall_score if hasattr(resume, 'overall_score') else None
                })
            
            # Get recent interviews
            recent_interviews = db.query(Interview).filter(
                Interview.user_id == user_id
            ).order_by(desc(Interview.created_at)).limit(5).all()
            
            for interview in recent_interviews:
                activities.append({
                    "type": "interview",
                    "title": f"Interview: {interview.interview_type.value if hasattr(interview.interview_type, 'value') else interview.interview_type} - {interview.difficulty.value if hasattr(interview.difficulty, 'value') else interview.difficulty}",
                    "timestamp": interview.created_at,
                    "status": interview.status.value if hasattr(interview.status, 'value') else interview.status
                })
            
            # Sort by timestamp and return top 10
            activities.sort(key=lambda x: x["timestamp"], reverse=True)
            return activities[:10]
            
        except Exception as e:
            logger.error(f"Error getting recent activities: {str(e)}")
            return []
    
    def _get_upcoming_interviews(self, db: Session, user_id: int) -> List[Dict[str, Any]]:
        """Get upcoming interviews"""
        try:
            upcoming = db.query(Interview).filter(
                Interview.user_id == user_id,
                Interview.status.in_([InterviewStatus.PENDING, InterviewStatus.SCHEDULED])
            ).order_by(Interview.scheduled_at).limit(5).all()
            
            return [
                {
                    "id": interview.id,
                    "type": interview.interview_type.value if hasattr(interview.interview_type, 'value') else interview.interview_type,
                    "difficulty": interview.difficulty.value if hasattr(interview.difficulty, 'value') else interview.difficulty,
                    "scheduled_at": interview.scheduled_at,
                    "status": interview.status.value if hasattr(interview.status, 'value') else interview.status
                }
                for interview in upcoming
            ]
            
        except Exception as e:
            logger.error(f"Error getting upcoming interviews: {str(e)}")
            return []
    
    def _get_latest_resume_score(self, db: Session, user_id: int) -> Optional[float]:
        """Get latest resume score"""
        try:
            latest_resume = db.query(Resume).filter(
                Resume.user_id == user_id
            ).order_by(desc(Resume.created_at)).first()
            
            return latest_resume.overall_score if latest_resume and hasattr(latest_resume, 'overall_score') else None
            
        except Exception as e:
            logger.error(f"Error getting latest resume score: {str(e)}")
            return None
    
    def _get_confidence_score(self, db: Session, user_id: int) -> Optional[float]:
        """Get average confidence score from recent interviews"""
        try:
            recent_interviews = db.query(Interview).filter(
                Interview.user_id == user_id,
                Interview.status == InterviewStatus.COMPLETED,
                Interview.confidence_score.isnot(None)
            ).order_by(desc(Interview.created_at)).limit(5).all()
            
            if not recent_interviews:
                return 0  # Return 0 instead of None for new users
            
            total_score = sum(interview.confidence_score for interview in recent_interviews)
            return total_score / len(recent_interviews)
            
        except Exception as e:
            logger.error(f"Error getting confidence score: {str(e)}")
            return 0  # Return 0 on error instead of None
    
    def delete_user(self, db: Session, user_id: int) -> bool:
        """Delete user account"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            db.delete(user)
            db.commit()
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete user"
            )
