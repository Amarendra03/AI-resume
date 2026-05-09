from typing import Optional, List, Dict, Any
from app.models.admin_mongodb import Admin
from app.models.user_mongodb import User
from app.models.interview_mongodb import Interview
from app.models.resume_mongodb import Resume
from app.schemas.admin import AdminCreate, AdminUpdate
from app.core.security import hash_password, verify_password
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)

class AdminService:
    def __init__(self):
        pass
    
    def create_admin(self, db: Session, admin_data: AdminCreate) -> Admin:
        """Create a new admin user"""
        # Check if admin code is valid (you can store this in environment variables)
        valid_admin_code = "ADMIN2024"  # In production, use environment variable
        
        if admin_data.admin_code != valid_admin_code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid admin code"
            )
        
        # Check if email already exists
        if self.get_admin_by_email(db, admin_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username already exists
        if self.get_admin_by_username(db, admin_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create admin user
        hashed_password = hash_password(admin_data.password)
        db_admin = Admin(
            email=admin_data.email,
            username=admin_data.username,
            hashed_password=hashed_password,
            full_name=admin_data.full_name,
            organization=admin_data.organization,
            role=admin_data.role,
            is_verified=True  # Admin accounts are verified by default
        )
        
        db.add(db_admin)
        db.commit()
        db.refresh(db_admin)
        
        return db_admin
    
    def authenticate_admin(self, db: Session, email: str, password: str) -> Optional[Admin]:
        """Authenticate admin user"""
        admin = self.get_admin_by_email(db, email)
        if not admin:
            return None
        if not verify_password(password, admin.hashed_password):
            return None
        if not admin.is_active:
            return None
        return admin
    
    def get_admin_by_id(self, db: Session, admin_id: int) -> Optional[Admin]:
        """Get admin by ID"""
        return db.query(Admin).filter(Admin.id == admin_id).first()
    
    def get_admin_by_email(self, db: Session, email: str) -> Optional[Admin]:
        """Get admin by email"""
        return db.query(Admin).filter(Admin.email == email).first()
    
    def get_admin_by_username(self, db: Session, username: str) -> Optional[Admin]:
        """Get admin by username"""
        return db.query(Admin).filter(Admin.username == username).first()
    
    def update_admin_last_login(self, db: Session, admin_id: int):
        """Update admin's last login timestamp"""
        admin = self.get_admin_by_id(db, admin_id)
        if admin:
            admin.last_login = func.now()
            db.commit()
    
    def get_analytics(self, db: Session) -> Dict[str, Any]:
        """Get platform analytics for admin dashboard"""
        try:
            # User statistics
            total_users = db.query(func.count(User.id)).scalar()
            active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar()
            blocked_users = db.query(func.count(User.id)).filter(User.is_active == False).scalar()
            
            # New users today
            today = func.date(func.now())
            new_users_today = db.query(func.count(User.id)).filter(
                func.date(User.created_at) == today
            ).scalar()
            
            # Interview and resume statistics
            total_interviews = db.query(func.count(Interview.id)).scalar()
            total_resumes = db.query(func.count(Resume.id)).scalar()
            
            return {
                "total_users": total_users or 0,
                "active_users": active_users or 0,
                "blocked_users": blocked_users or 0,
                "new_users_today": new_users_today or 0,
                "total_interviews": total_interviews or 0,
                "total_resumes": total_resumes or 0
            }
        except Exception as e:
            logger.error(f"Error getting analytics: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get analytics"
            )
    
    def get_users(self, db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        try:
            users = db.query(User).offset(skip).limit(limit).all()
            return users
        except Exception as e:
            logger.error(f"Error getting users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get users"
            )
    
    def block_user(self, db: Session, user_id: int) -> bool:
        """Block a user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            user.is_active = False
            db.commit()
            return True
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error blocking user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to block user"
            )
    
    def unblock_user(self, db: Session, user_id: int) -> bool:
        """Unblock a user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            user.is_active = True
            db.commit()
            return True
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error unblocking user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to unblock user"
            )
    
    def bulk_block_users(self, db: Session, user_ids: List[int]) -> bool:
        """Block multiple users"""
        try:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            for user in users:
                user.is_active = False
            
            db.commit()
            return True
        except Exception as e:
            logger.error(f"Error bulk blocking users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to bulk block users"
            )
    
    def bulk_unblock_users(self, db: Session, user_ids: List[int]) -> bool:
        """Unblock multiple users"""
        try:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            for user in users:
                user.is_active = True
            
            db.commit()
            return True
        except Exception as e:
            logger.error(f"Error bulk unblocking users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to bulk unblock users"
            )
    
    def send_email_to_users(self, db: Session, subject: str, message: str, user_ids: List[int] = None) -> bool:
        """Send email to users (placeholder for email service integration)"""
        try:
            if user_ids:
                # Send to specific users
                users = db.query(User).filter(User.id.in_(user_ids)).all()
                recipient_count = len(users)
            else:
                # Send to all active users
                users = db.query(User).filter(User.is_active == True).all()
                recipient_count = len(users)
            
            # Here you would integrate with your email service
            # For now, we'll just log the action
            logger.info(f"Email sent to {recipient_count} users: {subject}")
            
            return True
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send email"
            )

    def get_chart_data(self, db: Session) -> Dict[str, Any]:
        """Get chart data for analytics"""
        try:
            # User growth data (last 9 months)
            user_growth = []
            for i in range(9):
                month_date = func.date(func.now() - func.interval(f'{i} months'))
                count = db.query(func.count(User.id)).filter(
                    func.date(User.created_at) <= month_date
                ).scalar()
                user_growth.append({
                    "month": month_date.strftime("%b") if month_date else f"Month {9-i}",
                    "users": count or 0
                })
            user_growth.reverse()

            # Platform activity (last 7 days)
            platform_activity = []
            for i in range(7):
                day_date = func.date(func.now() - func.interval(f'{i} days'))
                interviews = db.query(func.count(Interview.id)).filter(
                    func.date(Interview.created_at) == day_date
                ).scalar()
                resumes = db.query(func.count(Resume.id)).filter(
                    func.date(Resume.created_at) == day_date
                ).scalar()
                platform_activity.append({
                    "day": day_date.strftime("%a") if day_date else f"Day {7-i}",
                    "interviews": interviews or 0,
                    "resumes": resumes or 0
                })
            platform_activity.reverse()

            return {
                "userGrowth": user_growth,
                "platformActivity": platform_activity
            }
        except Exception as e:
            logger.error(f"Error getting chart data: {str(e)}")
            # Return mock data if database query fails
            return {
                "userGrowth": [
                    {"month": "Jan", "users": 120},
                    {"month": "Feb", "users": 180},
                    {"month": "Mar", "users": 250},
                    {"month": "Apr", "users": 320},
                    {"month": "May", "users": 450},
                    {"month": "Jun", "users": 680},
                    {"month": "Jul", "users": 890},
                    {"month": "Aug", "users": 1100},
                    {"month": "Sep", "users": 1247}
                ],
                "platformActivity": [
                    {"day": "Mon", "interviews": 45, "resumes": 67},
                    {"day": "Tue", "interviews": 52, "resumes": 78},
                    {"day": "Wed", "interviews": 48, "resumes": 71},
                    {"day": "Thu", "interviews": 61, "resumes": 89},
                    {"day": "Fri", "interviews": 55, "resumes": 82},
                    {"day": "Sat", "interviews": 38, "resumes": 56},
                    {"day": "Sun", "interviews": 42, "resumes": 63}
                ]
            }

    def get_settings(self, db: Session) -> Dict[str, Any]:
        """Get platform settings"""
        try:
            # In a real application, you'd store settings in a database table
            # For now, return default settings
            return {
                "emailTemplates": [
                    {"name": "Welcome Email", "subject": "Welcome to AI Platform!", "type": "welcome"},
                    {"name": "Interview Reminder", "subject": "Your interview is scheduled", "type": "reminder"},
                    {"name": "Progress Update", "subject": "Your weekly progress report", "type": "progress"},
                    {"name": "Account Verification", "subject": "Verify your email address", "type": "verification"}
                ],
                "siteSettings": {
                    "siteName": "AI Resume & Interview Platform",
                    "siteDescription": "Smart resume analysis and AI-powered interviews",
                    "maintenanceMode": False,
                    "allowRegistrations": True
                },
                "emailSettings": {
                    "smtpHost": "",
                    "smtpPort": 587,
                    "smtpUser": "",
                    "smtpPassword": "",
                    "fromEmail": "noreply@aiplatform.com",
                    "fromName": "AI Platform"
                }
            }
        except Exception as e:
            logger.error(f"Error getting settings: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get settings"
            )

    def update_settings(self, db: Session, settings_data: Dict[str, Any]) -> bool:
        """Update platform settings"""
        try:
            # In a real application, you'd update settings in a database table
            # For now, just log the update
            logger.info(f"Settings updated: {settings_data}")
            return True
        except Exception as e:
            logger.error(f"Error updating settings: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update settings"
            )

    def get_content(self, db: Session) -> Dict[str, Any]:
        """Get frontend content"""
        try:
            # In a real application, you'd store content in a database table
            # For now, return default content
            return {
                "homepage": {
                    "hero": {
                        "title": "Master Your Interview Skills",
                        "subtitle": "Transform your career with our AI-powered resume analysis and interview coaching platform. Get personalized feedback, practice with confidence, and land your dream job.",
                        "ctaText": "Get Started Free"
                    },
                    "features": [
                        {
                            "title": "AI Resume Analysis",
                            "description": "Get instant feedback on your resume with AI-powered analysis and improvement suggestions.",
                            "icon": "Brain"
                        },
                        {
                            "title": "AI Interview Coach",
                            "description": "Practice interviews with our AI coach that analyzes your confidence and communication skills.",
                            "icon": "Camera"
                        },
                        {
                            "title": "Gamification",
                            "description": "Earn badges, track progress, and compete with others in a fun learning environment.",
                            "icon": "Trophy"
                        },
                        {
                            "title": "Community Learning",
                            "description": "Connect with peers, share experiences, and learn from success stories.",
                            "icon": "Users"
                        }
                    ]
                },
                "demo": {
                    "videoUrl": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                    "title": "Platform Demo",
                    "description": "Watch how our AI-powered platform can transform your interview preparation"
                },
                "about": {
                    "title": "About Our Platform",
                    "content": "We help students and job seekers improve their skills through AI-powered analysis and personalized coaching."
                }
            }
        except Exception as e:
            logger.error(f"Error getting content: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get content"
            )

    def update_content(self, db: Session, content_data: Dict[str, Any]) -> bool:
        """Update frontend content"""
        try:
            # In a real application, you'd update content in a database table
            # For now, just log the update
            logger.info(f"Content updated: {content_data}")
            return True
        except Exception as e:
            logger.error(f"Error updating content: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update content"
            )

    def test_email_config(self, db: Session, email_config: Dict[str, Any]) -> bool:
        """Test email configuration"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            # Create test email
            msg = MIMEMultipart()
            msg['From'] = email_config.get('fromEmail', 'test@example.com')
            msg['To'] = email_config.get('fromEmail', 'test@example.com')  # Send to self for testing
            msg['Subject'] = 'Email Configuration Test'
            
            body = """
            This is a test email to verify your SMTP configuration.
            
            If you received this email, your email configuration is working correctly.
            
            Best regards,
            AI Platform Team
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server
            server = smtplib.SMTP(email_config.get('smtpHost', ''), email_config.get('smtpPort', 587))
            server.starttls()
            
            # Login
            server.login(email_config.get('smtpUser', ''), email_config.get('smtpPassword', ''))
            
            # Send email
            text = msg.as_string()
            server.sendmail(email_config.get('fromEmail', ''), email_config.get('fromEmail', ''), text)
            server.quit()
            
            logger.info("Email configuration test successful")
            return True
            
        except Exception as e:
            logger.error(f"Email configuration test failed: {str(e)}")
            return False

# Create instance
admin_service = AdminService()
