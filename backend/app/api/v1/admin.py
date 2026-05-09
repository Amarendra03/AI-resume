from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.services.admin_service import admin_service
from app.schemas.admin import AdminCreate, AdminLogin, AdminToken, AdminOut
from app.core.security import create_access_token
from app.models.admin_mongodb import Admin
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()

# Dependency to get current admin
async def get_current_admin(
    authorization: str = Header(..., description="Authorization header with Bearer token"),
    db: Session = Depends(get_db)
) -> Admin:
    try:
        # Extract token from Authorization header
        if not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header"
            )
        
        token = authorization.replace("Bearer ", "")
        
        # Decode JWT token to get admin_id
        from app.core.security import get_current_user
        admin_id_str = get_current_user(token)
        if not admin_id_str:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        try:
            admin_id = int(admin_id_str)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token format"
            )
        
        admin = admin_service.get_admin_by_id(db, admin_id)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid admin token"
            )
        
        if not admin.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin account is inactive"
            )
        
        return admin
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current admin: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate admin credentials"
        )

@router.post("/register", response_model=AdminToken, status_code=status.HTTP_201_CREATED)
async def register_admin(
    admin_data: AdminCreate,
    db: Session = Depends(get_db)
):
    """Register a new admin user"""
    try:
        admin = admin_service.create_admin(db, admin_data)
        
        # Create access token
        access_token = create_access_token(str(admin.id))
        
        return AdminToken(
            access_token=access_token,
            token_type="bearer",
            admin_id=admin.id,
            username=admin.username,
            email=admin.email,
            role=admin.role
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering admin: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register admin"
        )

@router.post("/login", response_model=AdminToken)
async def login_admin(
    admin_data: AdminLogin,
    db: Session = Depends(get_db)
):
    """Admin login"""
    try:
        admin = admin_service.authenticate_admin(db, admin_data.email, admin_data.password)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        # Update last login
        admin_service.update_admin_last_login(db, admin.id)
        
        # Create access token
        access_token = create_access_token(str(admin.id))
        
        return AdminToken(
            access_token=access_token,
            token_type="bearer",
            admin_id=admin.id,
            username=admin.username,
            email=admin.email,
            role=admin.role
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error logging in admin: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to login admin"
        )

@router.get("/me", response_model=AdminOut)
async def get_current_admin_info(
    current_admin: Admin = Depends(get_current_admin)
):
    """Get current admin information"""
    return current_admin

@router.post("/verify")
async def verify_admin_token(
    current_admin: Admin = Depends(get_current_admin)
):
    """Verify admin token"""
    return {
        "valid": True,
        "admin": {
            "id": current_admin.id,
            "email": current_admin.email,
            "username": current_admin.username,
            "full_name": current_admin.full_name,
            "role": current_admin.role
        }
    }

@router.get("/analytics")
async def get_platform_analytics(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get platform analytics for admin dashboard"""
    try:
        analytics = admin_service.get_analytics(db)
        return analytics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get analytics"
        )

@router.get("/users")
async def get_all_users(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all users with pagination"""
    try:
        users = admin_service.get_users(db, skip=skip, limit=limit)
        return users
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get users"
        )

@router.post("/users/{user_id}/block")
async def block_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Block a user"""
    try:
        success = admin_service.block_user(db, user_id)
        if success:
            return {"message": "User blocked successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to block user"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error blocking user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to block user"
        )

@router.post("/users/{user_id}/unblock")
async def unblock_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Unblock a user"""
    try:
        success = admin_service.unblock_user(db, user_id)
        if success:
            return {"message": "User unblocked successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to unblock user"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error unblocking user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unblock user"
        )

@router.post("/users/bulk/block")
async def bulk_block_users(
    user_ids: List[int],
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Block multiple users"""
    try:
        success = admin_service.bulk_block_users(db, user_ids)
        if success:
            return {"message": f"{len(user_ids)} users blocked successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to block users"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error bulk blocking users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to block users"
        )

@router.post("/users/bulk/unblock")
async def bulk_unblock_users(
    user_ids: List[int],
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Unblock multiple users"""
    try:
        success = admin_service.bulk_unblock_users(db, user_ids)
        if success:
            return {"message": f"{len(user_ids)} users unblocked successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to unblock users"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error bulk unblocking users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unblock users"
        )

@router.post("/send-email")
async def send_email_to_users(
    subject: str,
    message: str,
    user_ids: Optional[List[int]] = None,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Send email to users"""
    try:
        success = admin_service.send_email_to_users(db, subject, message, user_ids)
        if success:
            recipient_count = len(user_ids) if user_ids else "all active users"
            return {"message": f"Email sent successfully to {recipient_count}"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send email"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send email"
        )

@router.get("/charts")
async def get_chart_data(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get chart data for analytics"""
    try:
        chart_data = admin_service.get_chart_data(db)
        return chart_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting chart data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get chart data"
        )

@router.get("/settings")
async def get_settings(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get platform settings"""
    try:
        settings = admin_service.get_settings(db)
        return settings
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get settings"
        )

@router.put("/settings")
async def update_settings(
    settings_data: dict,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update platform settings"""
    try:
        success = admin_service.update_settings(db, settings_data)
        if success:
            return {"message": "Settings updated successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update settings"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update settings"
        )

@router.get("/content")
async def get_content(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get frontend content (Admin only)"""
    try:
        content = admin_service.get_content(db)
        return content
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get content"
        )

@router.get("/public/content")
async def get_public_content():
    """Get frontend content (Public - no auth required)"""
    try:
        content = admin_service.get_content(None)  # No DB needed for mock data
        return content
    except Exception as e:
        logger.error(f"Error getting public content: {str(e)}")
        # Return default content if there's an error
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

@router.put("/content")
async def update_content(
    content_data: dict,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update frontend content"""
    try:
        success = admin_service.update_content(db, content_data)
        if success:
            return {"message": "Content updated successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update content"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating content: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update content"
        )

@router.post("/test-email")
async def test_email_config(
    email_config: dict,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Test email configuration"""
    try:
        success = admin_service.test_email_config(db, email_config)
        if success:
            return {"message": "Email configuration test successful"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Email configuration test failed"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error testing email config: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to test email configuration"
        )
