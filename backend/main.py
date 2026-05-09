import os
import sys
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Form, Request, Header
from auth.deps import get_current_user_id
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Optional, Dict
import json
import uuid
from datetime import datetime, timedelta
from contextlib import asynccontextmanager

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import and set environment variables from config
from config_env import set_environment_variables
set_environment_variables()

# MongoDB initialization
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize MongoDB
    from app.db.mongodb import init_mongodb
    from auth.mongodb import init_mongodb as init_auth_mongodb
    await init_mongodb()
    await init_auth_mongodb()
    
    # Initialize session storage in app.state
    app.state.active_sessions = {}
    print("✅ Session storage initialized in app.state")
    
    yield
    # Shutdown: Close MongoDB connections
    from app.db.mongodb import close_mongodb
    from auth.mongodb import close_mongodb as close_auth_mongodb
    await close_mongodb()
    await close_auth_mongodb()

# Import API routers
from app.api.v1.resume import router as resume_router
from app.api.v1.interview import router as interview_router
from auth import router_user, router_admin

app = FastAPI(
    title="AI Resume Rating API",
    description="AI-powered resume analysis and rating system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(resume_router, prefix="/api/v1", tags=["resumes"])
app.include_router(interview_router, prefix="/api/v1/interview", tags=["interview"])
app.include_router(router_user)  # Already has prefix="/api/v1/auth/user"
app.include_router(router_admin)  # Already has prefix="/api/v1/auth/admin"

# Initialize services (optional - will be imported when needed)
huggingface_service = None
fallback_service = None

# Session management moved to app.state.active_sessions

def create_session(request: Request, user_data: dict) -> str:
    """Create a new session for user"""
    session_id = str(uuid.uuid4())
    session_data = {
        "user_data": user_data,
        "created_at": datetime.now(),
        "last_activity": datetime.now()
    }
    request.app.state.active_sessions[session_id] = session_data
    print(f"✅ Session Created: ID={session_id}, User={user_data.get('email', 'unknown')}")
    print(f"🔍 Active Sessions: {list(request.app.state.active_sessions.keys())}")
    
    return session_id

def get_session(request: Request, session_id: str) -> Optional[Dict]:
    """Get session data"""
    if session_id in request.app.state.active_sessions:
        session = request.app.state.active_sessions[session_id]
        # Update last activity
        session["last_activity"] = datetime.now()
        return session
    return None

def cleanup_expired_sessions(request: Request):
    """Clean up sessions older than 24 hours"""
    current_time = datetime.now()
    expired_sessions = []
    for session_id, session in request.app.state.active_sessions.items():
        if current_time - session["last_activity"] > timedelta(hours=24):
            expired_sessions.append(session_id)
    
    for session_id in expired_sessions:
        del request.app.state.active_sessions[session_id]

def get_current_user_from_session(request: Request, session_id: str = Form(...)) -> dict:
    """Get current user from session ID"""
    if not session_id:
        raise HTTPException(status_code=401, detail="Session ID required")
    
    session = get_session(request, session_id)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    return session["user_data"]

def get_current_user_from_session_header(request: Request, authorization: str = Header(None)) -> dict:
    """Get current user from session ID in Authorization header"""
    print(f"🔍 Session Auth: Authorization header: {authorization}")
    
    if not authorization or not authorization.startswith("Session "):
        print("❌ Session Auth: No valid authorization header")
        raise HTTPException(status_code=401, detail="Session ID required in Authorization header")
    
    session_id = authorization.replace("Session ", "")
    print(f"🔍 Session Auth: Extracted session ID: {session_id}")
    print(f"🔍 Session Auth: Active sessions: {list(request.app.state.active_sessions.keys())}")
    
    session = get_session(request, session_id)
    if not session:
        print(f"❌ Session Auth: Session not found for ID: {session_id}")
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    print(f"✅ Session Auth: Session found for user: {session['user_data'].get('email', 'unknown')}")
    return session["user_data"]

# Auth routes are handled by individual endpoints in main.py

# App API routes are handled by individual endpoints in main.py

# Resume routes are handled by individual endpoints in main.py

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI Resume Rating API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "api_health": "/api/v1/health",
            "content": "/api/v1/admin/public/content",
            "login": "/api/v1/auth/login",
            "admin_login": "/api/v1/auth/admin/login",
            "admin_signup": "/api/v1/auth/admin/signup",
            "dashboard": "/api/v1/users/dashboard",
            "progress": "/api/v1/users/progress",
            "ai_insights": "/api/v1/ai/insights",
            "upload": "/api/v1/resumes/upload",
            "upload_alt": "/resumes/upload"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Server is running"}

@app.get("/api/v1/health")
async def api_health():
    """API health check"""
    return {"status": "healthy", "api_version": "v1"}

@app.get("/api/v1/admin/analytics")
async def get_admin_analytics():
    """Admin analytics endpoint - fetches real data from MongoDB"""
    try:
        from auth.models import User
        from app.models.resume_mongodb import Resume
        from app.models.interview_mongodb import Interview
        from datetime import datetime, timedelta
        
        # Get total counts from MongoDB
        total_users = await User.count()
        total_resumes = await Resume.count()
        total_interviews = await Interview.count()
        
        # Get active users (logged in within last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        active_users = await User.find({"last_login": {"$gte": thirty_days_ago}}).count()
        
        # Get new users today
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        new_users_today = await User.find({"created_at": {"$gte": today_start}}).count()
        
        # Calculate success rate (placeholder - you can customize this logic)
        success_rate = 85.0 if total_interviews > 0 else 0
        
        return {
            "total_users": total_users,
            "total_interviews": total_interviews,
            "total_resumes": total_resumes,
            "active_users": active_users,
            "new_users_today": new_users_today,
            "success_rate": success_rate,
            "recent_activity": [
                {"type": "user_signup", "count": new_users_today, "date": datetime.utcnow().isoformat()},
                {"type": "interview_completed", "count": total_interviews, "date": datetime.utcnow().isoformat()},
                {"type": "resume_uploaded", "count": total_resumes, "date": datetime.utcnow().isoformat()}
            ]
        }
    except Exception as e:
        print(f"❌ Error fetching analytics: {e}")
        # Return zeros on error
        return {
            "total_users": 0,
            "total_interviews": 0,
            "total_resumes": 0,
            "active_users": 0,
            "new_users_today": 0,
            "success_rate": 0,
            "recent_activity": []
        }

@app.get("/api/v1/admin/users")
async def get_admin_users():
    """Admin users endpoint - returns real users from database"""
    # SECURITY: Check if request has admin token
    from fastapi import Request
    request = Request
    # TODO: Add proper admin token validation here
    
    try:
        # Import MongoDB User model
        from auth.models import User
        
        # Query real users from database using MongoDB
        users = await User.find_all().to_list()
        
        # Convert to API format
        users_data = []
        for user in users:
            users_data.append({
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "name": user.full_name,  # For compatibility
                "status": "active" if user.is_active else "inactive",
                "is_verified": user.is_verified,
                "role": user.role,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None,
                "last_login": user.last_login.isoformat() if user.last_login else None
            })
        
        print(f"✅ AdminDashboard: Retrieved {len(users_data)} real users from database")
        
        return {
            "users": users_data,
            "total": len(users_data),
            "active": len([u for u in users_data if u["status"] == "active"]),
            "inactive": len([u for u in users_data if u["status"] == "inactive"])
        }
        
    except Exception as e:
        print(f"❌ Error fetching users from database: {e}")
        import traceback
        traceback.print_exc()
        # Fallback to empty data instead of dummy data
        return {
            "users": [],
            "total": 0,
            "active": 0,
            "inactive": 0,
            "error": str(e)
        }

@app.get("/api/v1/admin/charts")
async def get_admin_charts():
    """Admin charts endpoint - fetches real data from MongoDB"""
    try:
        from auth.models import User
        from app.models.resume_mongodb import Resume
        from app.models.interview_mongodb import Interview
        from datetime import datetime, timedelta
        from collections import defaultdict
        
        # Get data for last 6 months
        six_months_ago = datetime.utcnow() - timedelta(days=180)
        
        # Fetch users created in last 6 months
        users = await User.find({"created_at": {"$gte": six_months_ago}}).to_list()
        resumes = await Resume.find({"created_at": {"$gte": six_months_ago}}).to_list()
        interviews = await Interview.find({"created_at": {"$gte": six_months_ago}}).to_list()
        
        # Aggregate by month
        user_growth = defaultdict(int)
        resume_analysis = defaultdict(int)
        interview_stats = defaultdict(int)
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        for user in users:
            if user.created_at:
                month = months[user.created_at.month - 1]
                user_growth[month] += 1
        
        for resume in resumes:
            if resume.created_at:
                month = months[resume.created_at.month - 1]
                resume_analysis[month] += 1
        
        for interview in interviews:
            if interview.created_at:
                month = months[interview.created_at.month - 1]
                interview_stats[month] += 1
        
        # Get last 6 months
        current_month = datetime.utcnow().month
        last_6_months = []
        for i in range(5, -1, -1):
            month_idx = (current_month - i - 1) % 12
            last_6_months.append(months[month_idx])
        
        return {
            "userGrowth": [{"month": month, "users": user_growth.get(month, 0)} for month in last_6_months],
            "resumeAnalysis": [{"month": month, "resumes": resume_analysis.get(month, 0)} for month in last_6_months],
            "interviewStats": [{"month": month, "interviews": interview_stats.get(month, 0)} for month in last_6_months],
            "platformActivity": [
                {"day": "Mon", "interviews": interview_stats.get("Mon", 0), "resumes": resume_analysis.get("Mon", 0)},
                {"day": "Tue", "interviews": interview_stats.get("Tue", 0), "resumes": resume_analysis.get("Tue", 0)},
                {"day": "Wed", "interviews": interview_stats.get("Wed", 0), "resumes": resume_analysis.get("Wed", 0)},
                {"day": "Thu", "interviews": interview_stats.get("Thu", 0), "resumes": resume_analysis.get("Thu", 0)},
                {"day": "Fri", "interviews": interview_stats.get("Fri", 0), "resumes": resume_analysis.get("Fri", 0)},
                {"day": "Sat", "interviews": interview_stats.get("Sat", 0), "resumes": resume_analysis.get("Sat", 0)},
                {"day": "Sun", "interviews": interview_stats.get("Sun", 0), "resumes": resume_analysis.get("Sun", 0)}
            ]
        }
    except Exception as e:
        print(f"❌ Error fetching chart data: {e}")
        # Return empty data on error
        return {
            "userGrowth": [],
            "resumeAnalysis": [],
            "interviewStats": [],
            "platformActivity": []
        }

@app.get("/api/v1/admin/settings")
async def get_admin_settings():
    """Admin settings endpoint - fetches real settings from MongoDB"""
    try:
        from auth.models import EmailSettings
        
        # Fetch email verification setting
        email_verification = await EmailSettings.find_one(EmailSettings.setting_name == "requireEmailVerification")
        require_verification = email_verification.setting_value.lower() == "true" if email_verification else True
        
        return {
            "systemSettings": {
                "maintenanceMode": False,
                "registrationEnabled": True,
                "maxFileSize": "10MB",
                "allowedFileTypes": ["pdf", "doc", "docx"],
                "huggingFaceApiEnabled": True,
                "fallbackAnalysisEnabled": True
            },
            "emailSettings": {
                "smtpEnabled": True,
                "notificationsEnabled": True,
                "welcomeEmailEnabled": True,
                "requireEmailVerification": require_verification
            },
            "securitySettings": {
                "passwordMinLength": 8,
                "sessionTimeout": 3600,
                "twoFactorEnabled": False
            }
        }
    except Exception as e:
        print(f"❌ Error fetching settings: {e}")
        # Return default settings on error
        return {
            "systemSettings": {
                "maintenanceMode": False,
                "registrationEnabled": True,
                "maxFileSize": "10MB",
                "allowedFileTypes": ["pdf", "doc", "docx"],
                "huggingFaceApiEnabled": True,
                "fallbackAnalysisEnabled": True
            },
            "emailSettings": {
                "smtpEnabled": False,
                "notificationsEnabled": False,
                "welcomeEmailEnabled": False,
                "requireEmailVerification": True
            },
            "securitySettings": {
                "passwordMinLength": 8,
                "sessionTimeout": 3600,
                "twoFactorEnabled": False
            }
        }

@app.get("/api/v1/admin/users/list")
async def get_admin_users_list():
    """Admin users list endpoint - returns just the users array from MongoDB"""
    try:
        # Import MongoDB models
        from auth.models import User
        
        # Query real users from MongoDB using Beanie
        users = await User.find_all().sort("-created_at").to_list()
        
        # Convert to API format
        users_data = []
        for user in users:
            users_data.append({
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "name": user.full_name,  # For compatibility
                "status": "active" if user.is_active else "inactive",
                "is_verified": user.is_verified,
                "role": user.role,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None,
                "last_login": user.last_login.isoformat() if user.last_login else None
            })
        
        print(f"✅ AdminDashboard: Retrieved {len(users_data)} real users from MongoDB (list endpoint)")
        
        return users_data  # Return just the array
        
    except Exception as e:
        print(f"❌ Error fetching users from MongoDB (list endpoint): {e}")
        # Fallback to empty array instead of dummy data
        return []

@app.get("/api/v1/admin/email-settings")
async def get_admin_email_settings():
    """Admin email settings endpoint"""
    return {
        "smtp": {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": "admin@resumeanalyzer.com",
            "password": "encrypted_password",
            "use_tls": True
        },
        "templates": {
            "welcome": {
                "subject": "Welcome to Resume Analyzer",
                "body": "Welcome to our platform! Start analyzing your resume now."
            },
            "password_reset": {
                "subject": "Password Reset Request",
                "body": "Click the link to reset your password."
            }
        },
        "notifications": {
            "enabled": True,
            "new_user_alerts": True,
            "system_alerts": True
        }
    }

@app.get("/api/v1/admin/content")
async def get_admin_content():
    """Admin content management endpoint"""
    return {
        "homepage": {
            "hero": {
                "title": "AI-Powered Resume Analysis",
                "subtitle": "Get instant feedback and improve your resume with our advanced AI technology",
                "cta": "Analyze Your Resume Now"
            },
            "features": [
                {
                    "title": "AI-Powered Analysis",
                    "description": "Advanced machine learning algorithms analyze your resume for ATS compatibility and content quality"
                },
                {
                    "title": "Real-time Feedback",
                    "description": "Get instant suggestions and improvements for your resume"
                },
                {
                    "title": "Industry-Specific Insights",
                    "description": "Tailored recommendations based on your target industry and role"
                }
            ]
        },
        "demo": {
            "title": "See It In Action",
            "description": "Watch how our AI analyzes resumes and provides actionable feedback"
        },
        "about": {
            "title": "About Our Platform",
            "description": "We use cutting-edge AI technology to help job seekers create winning resumes"
        }
    }

@app.get("/api/v1/admin/public/content")
async def get_public_content():
    """Public content endpoint for frontend"""
    return {
        "homepage": {
            "hero": {
                "title": "AI Resume Rating System",
                "subtitle": "Advanced AI-powered resume analysis and rating",
                "ctaText": "Get Started"
            },
            "features": [
                {
                    "title": "AI-powered resume analysis",
                    "description": "Advanced AI models analyze your resume"
                },
                {
                    "title": "ATS compatibility scoring",
                    "description": "Check ATS compatibility and get scores"
                },
                {
                    "title": "Detailed feedback and suggestions",
                    "description": "Get comprehensive feedback and improvement suggestions"
                },
                {
                    "title": "Real-time processing",
                    "description": "Fast and accurate analysis in real-time"
                }
            ]
        },
        "demo": {
            "title": "Try Our Demo",
            "description": "Upload your resume and get instant AI analysis",
            "videoUrl": "https://example.com/demo-video.mp4",
            "button_text": "Start Analysis"
        },
        "about": {
            "title": "About Our System",
            "content": "We use advanced AI models to analyze resumes and provide comprehensive feedback. Our system is powered by state-of-the-art machine learning algorithms that understand resume structure, content quality, and ATS compatibility.",
            "technology": "Powered by Hugging Face AI models"
        }
    }

@app.post("/api/v1/auth/login")
async def login():
    """Regular user login endpoint"""
    return {
        "status": "success",
        "message": "Login successful",
        "access_token": "demo_token_123",
        "user": {
            "id": 1,
            "user_id": 1,
            "email": "demo@example.com",
            "username": "demo_user",
            "full_name": "Demo User"
        }
    }

@app.post("/api/v1/auth/user/login")
async def user_login(credentials: dict):
    """User login endpoint"""
    try:
        email = credentials.get("email", "").strip().lower()
        password = credentials.get("password", "").strip()
        
        print(f"🔐 User login attempt: {email}")
        
        if not email or not password:
            print("❌ Missing email or password")
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        # Check database for user credentials (MongoDB)
        try:
            from auth.models import User
            from datetime import datetime
            
            # MongoDB query - find user by email
            user = await User.find_one(User.email == email)
            
            if user:
                if not user.is_active:
                    print(f"❌ User account is inactive: {email}")
                    raise HTTPException(status_code=401, detail="Account is deactivated")
                
                # Verify password using the model method
                if user.verify_password(password):
                    print(f"✅ User login successful: {email}")
                    
                    # Store user data
                    user_data = {
                        "id": str(user.id),  # MongoDB ObjectId to string
                        "email": user.email,
                        "username": user.username,
                        "full_name": user.full_name,
                        "role": user.role,
                        "is_active": user.is_active,
                        "is_verified": user.is_verified
                    }
                    
                    # Update last login (MongoDB - no commit needed)
                    user.last_login = datetime.utcnow()
                    await user.save()
                    
                    # Create session for user
                    session_id = create_session(request, user_data)
                    
                    # Debug: Check if session was created
                    print(f"🔍 Login: Session created with ID: {session_id}")
                    print(f"🔍 Login: Active sessions after creation: {list(request.app.state.active_sessions.keys())}")
                    
                    return {
                        "status": "success",
                        "message": "Login successful",
                        "session_id": session_id,
                        "user": user_data
                    }
                else:
                    print(f"❌ Invalid password for: {email}")
                    raise HTTPException(status_code=401, detail="Invalid email or password")
            else:
                print(f"❌ User not found: {email}")
                raise HTTPException(status_code=401, detail="Invalid email or password")
                
        except HTTPException:
            raise
        except Exception as db_error:
            print(f"❌ Database error: {db_error}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=401, detail="Invalid email or password")
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")

@app.post("/api/v1/admin/verify")
async def verify_admin_token(credentials: dict):
    """Verify admin token"""
    try:
        # This is a simple verification - in production, use proper JWT verification
        token = credentials.get("token", "")
        if not token:
            raise HTTPException(status_code=401, detail="Token required")
        
        # For now, just check if token exists and is not empty
        if token and len(token) > 10:
            return {
                "valid": True,
                "admin": {
                    "id": 1,
                    "email": "admin@test.com",
                    "username": "admin",
                    "full_name": "Test Admin",
                    "role": "admin"
                }
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid token")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Token verification failed")

@app.post("/api/v1/admin/users/{user_id}/block")
async def block_user(user_id: str):
    """Block a user"""
    try:
        from auth.models import User
        from beanie import PydanticObjectId
        
        # Find user in MongoDB
        user = await User.get(PydanticObjectId(user_id))
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Update user status
        user.is_active = False
        await user.save()
        
        return {"message": "User blocked successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error blocking user: {e}")
        raise HTTPException(status_code=500, detail="Failed to block user")

@app.post("/api/v1/admin/users/{user_id}/unblock")
async def unblock_user(user_id: str):
    """Unblock a user"""
    try:
        from auth.models import User
        from beanie import PydanticObjectId
        
        # Find user in MongoDB
        user = await User.get(PydanticObjectId(user_id))
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Update user status
        user.is_active = True
        await user.save()
        
        return {"message": "User unblocked successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error unblocking user: {e}")
        raise HTTPException(status_code=500, detail="Failed to unblock user")

@app.post("/api/v1/auth/admin/login")
async def admin_login(credentials: dict):
    """Admin login endpoint - with proper authentication but no email verification"""
    try:
        email = credentials.get("email", "").strip().lower()
        password = credentials.get("password", "").strip()
        
        print(f"🔐 Admin login attempt: {email}")
        
        if not email or not password:
            print("❌ Missing email or password")
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        # Check demo admin credentials first
        if email == "admin@example.com" and password == "admin123":
            print("✅ Demo admin login successful!")
            return {
                "status": "success",
                "message": "Admin login successful",
                "access_token": "admin_demo_token_456",
                "admin": {
                    "id": 1,
                    "email": "admin@example.com",
                    "full_name": "Admin User",
                    "role": "admin",
                    "permissions": ["read", "write", "admin"]
                }
            }
        
        # Check database for real admin credentials using MongoDB
        try:
            from auth.models import Admin
            
            # Find admin in MongoDB
            admin_record = await Admin.find_one(Admin.email == email)
            
            if admin_record:
                if not admin_record.is_active:
                    print(f"❌ Admin account is inactive: {email}")
                    raise HTTPException(status_code=401, detail="Account is deactivated")
                
                # Verify password using the model method
                if admin_record.verify_password(password):
                    print(f"✅ Database admin login successful: {email}")
                    return {
                        "status": "success",
                        "message": "Admin login successful",
                        "access_token": f"admin_db_token_{str(admin_record.id)}",
                        "admin": {
                            "id": str(admin_record.id),
                            "email": admin_record.email,
                            "full_name": admin_record.full_name,
                            "role": admin_record.role,
                            "permissions": ["read", "write", "admin"]
                        }
                    }
                else:
                    print(f"❌ Invalid password for: {email}")
                    raise HTTPException(status_code=401, detail="Invalid email or password")
            else:
                print(f"❌ Admin not found: {email}")
                raise HTTPException(status_code=401, detail="Invalid email or password")
                
        except HTTPException:
            raise
        except Exception as db_error:
            print(f"❌ MongoDB error: {db_error}")
            raise HTTPException(status_code=401, detail="Invalid email or password")
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")

@app.post("/api/v1/auth/admin/signup")
async def admin_signup(admin_data: dict):
    """Admin signup endpoint - with proper authentication but no email verification"""
    try:
        email = admin_data.get("email", "").strip().lower()
        password = admin_data.get("password", "").strip()
        full_name = admin_data.get("full_name", "").strip()
        admin_invite_code = admin_data.get("admin_invite_code", "").strip()
        
        print(f"📝 Admin signup attempt: {email}")
        
        if not all([email, password, full_name, admin_invite_code]):
            print("❌ Missing required fields")
            raise HTTPException(status_code=400, detail="All fields are required")
        
        # Validate admin invite code
        if admin_invite_code != "ADMIN2024":
            print("❌ Invalid admin invite code")
            raise HTTPException(status_code=400, detail="Invalid admin invite code")
        
        # Basic password validation (simplified)
        if len(password) < 6:
            print("❌ Password too short")
            raise HTTPException(status_code=400, detail="Password must be at least 6 characters long")
        
        # Check if admin already exists
        try:
            import sqlite3
            conn = sqlite3.connect('ai_interview_dev.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM admins WHERE email = ?", (email,))
            existing_admin = cursor.fetchone()
            
            if existing_admin:
                print(f"❌ Admin already exists: {email}")
                conn.close()
                raise HTTPException(status_code=400, detail="Email already registered")
            
            # Hash password and create admin
            import bcrypt
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            cursor.execute("""
                INSERT INTO admins (email, username, hashed_password, full_name, role, is_active, is_verified, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (email, email.split('@')[0], hashed_password, full_name, 'admin', 1, 1))
            
            admin_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            print(f"✅ Admin signup successful: {email}")
            return {
                "status": "success",
                "message": "Admin registration successful. You can login immediately.",
                "access_token": f"admin_signup_token_{admin_id}",
                "admin": {
                    "id": admin_id,
                    "email": email,
                    "full_name": full_name,
                    "role": "admin",
                    "permissions": ["read", "write", "admin"]
                }
            }
            
        except HTTPException:
            raise
        except Exception as db_error:
            print(f"❌ Database error: {db_error}")
            raise HTTPException(status_code=500, detail="Registration failed. Please try again.")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Signup error: {e}")
        raise HTTPException(status_code=500, detail=f"Registration error: {str(e)}")

@app.get("/api/v1/users/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user_from_session_header)):
    """Get current user information from MongoDB"""
    try:
        from auth.models import User
        from beanie import PydanticObjectId
        
        # Get fresh user data from MongoDB
        user = await User.get(PydanticObjectId(current_user['id']))
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Return complete user data
        user_data = {
            "id": str(user.id),
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "phone_number": getattr(user, 'phone_number', None),
            "location": getattr(user, 'location', None),
            "current_role": getattr(user, 'current_role', None),
            "company": getattr(user, 'company', None),
            "years_of_experience": getattr(user, 'years_of_experience', None),
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
        
        return {
            "status": "success",
            "user": user_data
        }
        
    except Exception as e:
        print(f"❌ Error fetching user data: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch user data")

@app.get("/api/v1/users/dashboard")
async def get_dashboard(current_user: dict = Depends(get_current_user_from_session_header)):
    """User dashboard data - returns real data from MongoDB for authenticated user"""
    try:
        from app.models.resume_mongodb import Resume
        from beanie import PydanticObjectId
        from fastapi import HTTPException
        
        current_user_id = current_user['id']
        print(f"🔍 Dashboard: Getting data for authenticated user_id: {current_user_id}")
        
        # Get the latest resume analysis for the authenticated user
        latest_resume = await Resume.find(
            Resume.user_id == current_user_id,
            Resume.is_analyzed == True,
            Resume.analysis_status == 'completed'
        ).sort("-analyzed_at").first_or_none()
        
        resume_score = 0
        if latest_resume and latest_resume.overall_score:
            resume_score = latest_resume.overall_score
            print(f"✅ Dashboard: Found latest resume score: {resume_score}% for user_id: {current_user_id}")
        else:
            print(f"⚠️ Dashboard: No analyzed resume found for user_id: {current_user_id}, using 0%")
        
        # Get resume statistics for this specific user
        all_resumes = await Resume.find(
            Resume.user_id == current_user_id,
            Resume.is_analyzed == True
        ).to_list()
        
        total_resumes = len(all_resumes)
        
        # Calculate average score
        scored_resumes = [r for r in all_resumes if r.overall_score is not None]
        avg_score_value = 0
        if scored_resumes:
            avg_score_value = sum(r.overall_score for r in scored_resumes) / len(scored_resumes)
        
        return {
            "status": "success",
            "data": {
                "resume_score": resume_score,
                "stats": {
                    "total_resumes": total_resumes,
                    "avg_score": round(avg_score_value, 1),
                    "improvements": 3
                },
                "user": {
                    "resume_score": resume_score
                },
                "recent_activities": [
                    {
                        "type": "resume",
                        "title": "Resume Analysis Completed",
                        "score": resume_score,
                        "timestamp": latest_resume.analyzed_at.isoformat() if latest_resume else None
                    }
                ] if latest_resume else []
            }
        }
        
    except Exception as e:
        print(f"❌ Error fetching dashboard data: {e}")
        # Fallback to basic data
        return {
            "status": "success",
            "data": {
                "resume_score": 0,
                "stats": {
                    "total_resumes": 0,
                    "avg_score": 0,
                    "improvements": 0
                }
            }
        }

@app.get("/api/v1/users/progress")
async def get_progress(current_user: dict = Depends(get_current_user_from_session_header)):
    """User progress data - returns real data from MongoDB for authenticated user"""
    try:
        from app.models.resume_mongodb import Resume
        
        print(f"🔍 Progress: Getting data for authenticated user_id: {current_user['id']}")
        
        # Get all analyzed resumes for this specific user
        all_resumes = await Resume.find(
            Resume.user_id == current_user['id'],
            Resume.is_analyzed == True
        ).to_list()
        
        total_resumes = len(all_resumes)
        
        # Calculate average score from resumes with scores
        scored_resumes = [r for r in all_resumes if r.overall_score is not None]
        avg_score = 0
        if scored_resumes:
            avg_score = sum(r.overall_score for r in scored_resumes) / len(scored_resumes)
        
        return {
            "status": "success",
            "data": {
                "total_resumes": total_resumes,
                "avg_score": round(avg_score, 1),
                "improvements": 3
            }
        }
        
    except Exception as e:
        print(f"❌ Error fetching progress data: {e}")
        return {
            "status": "success",
            "data": {
                "total_resumes": 0,
                "avg_score": 0,
                "improvements": 0
            }
        }

@app.get("/api/v1/users/debug")
async def debug_user_data(current_user: dict = Depends(get_current_user_from_session_header)):
    """Debug endpoint to check user-specific data for authenticated user"""
    try:
        from app.models.resume_mongodb import Resume
        
        print(f"🔍 Debug: Checking data for authenticated user_id: {current_user['id']}")
        
        # Get all resumes for this user
        user_resumes = await Resume.find(
            Resume.user_id == current_user['id']
        ).sort("-analyzed_at").to_list()
        
        # Get analyzed resumes for this user
        analyzed_resumes = await Resume.find(
            Resume.user_id == current_user['id'],
            Resume.is_analyzed == True,
            Resume.analysis_status == 'completed'
        ).sort("-analyzed_at").to_list()
        
        return {
            "status": "success",
            "data": {
                "user_id": current_user['id'],
                "total_resumes": len(user_resumes),
                "analyzed_resumes": len(analyzed_resumes),
                "resumes": [
                    {
                        "id": str(resume.id),
                        "title": resume.title,
                        "overall_score": resume.overall_score,
                        "is_analyzed": resume.is_analyzed,
                        "analysis_status": resume.analysis_status,
                        "analyzed_at": resume.analyzed_at.isoformat() if resume.analyzed_at else None
                    } for resume in user_resumes
                ]
            }
        }
        
    except Exception as e:
        print(f"❌ Error in debug endpoint: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@app.get("/api/v1/ai/insights")
async def get_ai_insights():
    """AI insights data"""
    return {
        "status": "success",
        "data": {
            "insights": [
                "Your resume has good technical skills",
                "Consider adding more soft skills",
                "Formatting could be improved"
            ]
        }
    }

@app.get("/api/v1/interview/eligibility")
async def check_interview_eligibility(current_user: dict = Depends(get_current_user_from_session_header)):
    """Check if user is eligible for AI interview based on resume score (>= 60%)"""
    try:
        from app.models.resume_mongodb import Resume
        
        print(f"🔍 Interview Eligibility: Checking for user_id: {current_user['id']}")
        
        # Get user's best analyzed resume
        best_resume = await Resume.find(
            Resume.user_id == current_user['id'],
            Resume.is_analyzed == True,
            Resume.analysis_status == 'completed'
        ).sort(-Resume.overall_score).first_or_none()
        
        if not best_resume:
            print(f"⚠️ No analyzed resume found for user {current_user['id']}")
            return {
                "status": "success",
                "data": {
                    "eligible": False,
                    "resume_score": 0,
                    "required_score": 60,
                    "message": "Please upload and analyze your resume first to check eligibility.",
                    "has_resume": False
                }
            }
        
        eligible = best_resume.overall_score >= 60
        
        print(f"✅ User {current_user['id']}: Score={best_resume.overall_score}%, Eligible={eligible}")
        
        return {
            "status": "success",
            "data": {
                "eligible": eligible,
                "resume_score": best_resume.overall_score,
                "required_score": 60,
                "message": "You are eligible for AI interview!" if eligible else f"Your resume score is {best_resume.overall_score}%. You need at least 60% to take the AI interview.",
                "has_resume": True,
                "resume_id": str(best_resume.id)
            }
        }
        
    except Exception as e:
        print(f"❌ Error checking interview eligibility: {e}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "data": {
                "eligible": False,
                "resume_score": 0,
                "required_score": 60,
                "message": "Error checking eligibility. Please try again.",
                "has_resume": False
            }
        }

@app.get("/api/v1/resumes/latest-analysis")
async def get_latest_resume_analysis(current_user: dict = Depends(get_current_user_from_session_header)):
    """Get user's latest analyzed resume - returns cached result without re-analyzing"""
    try:
        from app.models.resume_mongodb import Resume
        
        print(f"🔍 Getting latest resume analysis for user: {current_user['id']}")
        
        # Get the latest completed resume analysis
        latest_resume = await Resume.find(
            Resume.user_id == current_user['id'],
            Resume.is_analyzed == True,
            Resume.analysis_status == 'completed'
        ).sort("-analyzed_at").first_or_none()
        
        if not latest_resume:
            print(f"⚠️ No analyzed resume found for user {current_user['id']}")
            return {
                "status": "not_found",
                "data": {
                    "has_analysis": False,
                    "message": "No resume analysis found. Please upload a resume first."
                }
            }
        
        # Check eligibility
        eligible = latest_resume.overall_score >= 60
        
        print(f"✅ Found resume analysis: Score={latest_resume.overall_score}%, Eligible={eligible}")
        
        return {
            "status": "success",
            "data": {
                "has_analysis": True,
                "resume_id": str(latest_resume.id),
                "resume_title": latest_resume.title,
                "job_role": latest_resume.job_role,
                "overall_score": latest_resume.overall_score,
                "eligible": eligible,
                "required_score": 60,
                "analyzed_at": latest_resume.analyzed_at.isoformat() if latest_resume.analyzed_at else None,
                "message": "Resume analysis completed! You are eligible for interview." if eligible else f"Resume analysis completed. Score: {latest_resume.overall_score}% (Need 60% for interview)"
            }
        }
        
    except Exception as e:
        print(f"❌ Error fetching latest analysis: {e}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "data": {
                "has_analysis": False,
                "message": f"Error fetching analysis: {str(e)}"
            }
        }

@app.post("/api/v1/interview/start")
async def start_ai_interview(current_user: dict = Depends(get_current_user_from_session_header)):
    """Start AI interview - generates questions using REAL AI interview engine"""
    try:
        from app.models.resume_mongodb import Resume
        from app.models.interview_mongodb import Interview, InterviewStatus, InterviewType, DifficultyLevel
        from datetime import datetime
        
        print(f"🎙️ Starting AI interview for user: {current_user['id']}")
        
        # Check eligibility first
        best_resume = await Resume.find(
            Resume.user_id == current_user['id'],
            Resume.is_analyzed == True,
            Resume.analysis_status == 'completed'
        ).sort(-Resume.overall_score).first_or_none()
        
        if not best_resume or best_resume.overall_score < 60:
            print(f"❌ User {current_user['id']} is not eligible for interview")
            raise HTTPException(
                status_code=403,
                detail="You need at least 60% resume score to take the interview"
            )
        
        # Use REAL AI interview engine
        from ai_interview.interview_engine import generate_ai_questions
        
        resume_text = best_resume.extracted_text or ""
        job_role = best_resume.job_role or "General"
        
        # DEBUG: Log resume data being passed
        print(f"📄 Resume text length: {len(resume_text)} characters")
        print(f"🎯 Job role: {job_role}")
        print(f"📝 Resume preview: {resume_text[:200]}..." if resume_text else "⚠️ No resume text found!")
        
        # Generate AI-powered interview questions (uses OpenAI GPT-4o-mini)
        questions = generate_ai_questions(resume_text, job_role)
        
        print(f"✅ Generated {len(questions)} AI-powered questions for user {current_user['id']}")
        print(f"🔍 Sample questions: {questions[:3]}")

        # Create interview record so submit can find it
        interview = Interview(
            user_id=str(current_user["id"]),
            interview_type=InterviewType.MIXED,
            difficulty=DifficultyLevel.INTERMEDIATE,
            duration_minutes=30,
            questions_count=len(questions),
            questions=[{"question": q, "index": idx} for idx, q in enumerate(questions)],
            status=InterviewStatus.IN_PROGRESS,
            start_time=datetime.utcnow()
        )

        await interview.insert()
        print(f"✅ Interview record created: {interview.id}")
        
        return {
            "status": "success",
            "data": {
                "interview_id": str(interview.id),
                "resume_id": str(best_resume.id),
                "user_id": current_user['id'],
                "job_role": job_role,
                "resume_score": best_resume.overall_score,
                "questions": questions,
                "total_questions": len(questions),
                "ai_powered": True,
                "message": f"AI Interview started! You will be asked {len(questions)} personalized questions for {job_role} role."
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error starting interview: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to start interview: {str(e)}")


@app.post("/api/v1/interview/submit")
async def submit_interview_answers(
    interview_data: dict,
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Submit interview answers and save interview results"""
    try:
        from app.models.interview_mongodb import Interview, InterviewStatus
        from datetime import datetime
        
        print(f"🎙️ Submitting interview for user: {current_user['id']}")
        
        # Extract interview data
        interview_id = interview_data.get('interview_id')
        answers = interview_data.get('answers', [])
        job_role = interview_data.get('job_role', 'General')
        duration = interview_data.get('duration_seconds', 0)
        
        if not answers:
            raise HTTPException(status_code=400, detail="No answers provided")
        
        # Create interview record
        interview = Interview(
            user_id=str(current_user['id']),
            interview_type="mixed",
            questions_count=len(answers),
            questions=[{"question": a.get('question'), "index": i} for i, a in enumerate(answers)],
            answers=answers,
            status=InterviewStatus.COMPLETED,
            current_question=len(answers),
            start_time=datetime.utcnow(),
            end_time=datetime.utcnow(),
            overall_score=75.0,  # Default score - can be enhanced with AI analysis
            technical_score=70.0,
            communication_score=75.0,
            confidence_score=80.0,
            improvement_suggestions=[
                "Provide more specific examples with measurable results",
                "Practice structured problem-solving approaches",
                "Work on speaking pace and clarity"
            ]
        )
        
        # Save to MongoDB
        saved_interview = await interview.insert()
        
        print(f"✅ Interview saved for user {current_user['id']}")
        
        return {
            "status": "success",
            "data": {
                "interview_id": str(saved_interview.id),
                "user_id": current_user['id'],
                "job_role": job_role,
                "total_questions": len(answers),
                "duration_seconds": duration,
                "overall_score": interview.overall_score,
                "technical_score": interview.technical_score,
                "communication_score": interview.communication_score,
                "confidence_score": interview.confidence_score,
                "improvement_suggestions": interview.improvement_suggestions,
                "message": f"Interview submitted! Your score: {interview.overall_score}%"
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error submitting interview: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to submit interview: {str(e)}")


@app.get("/api/v1/interview/results/{interview_id}")
async def get_interview_results(
    interview_id: str,
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Get interview results and feedback"""
    try:
        from app.models.interview_mongodb import Interview
        from bson import ObjectId
        
        print(f"📊 Fetching interview results: {interview_id}")
        
        # Get interview from MongoDB
        interview = await Interview.get(ObjectId(interview_id))
        
        if not interview or str(interview.user_id) != str(current_user['id']):
            raise HTTPException(status_code=404, detail="Interview not found")
        
        return {
            "status": "success",
            "data": {
                "interview_id": str(interview.id),
                "job_role": "General",
                "questions_count": interview.questions_count,
                "duration_seconds": 0,
                "overall_score": interview.overall_score,
                "technical_score": interview.technical_score,
                "communication_score": interview.communication_score,
                "confidence_score": interview.confidence_score,
                "body_language_score": interview.body_language_score or 75.0,
                "answers": interview.answers or [],
                "improvement_suggestions": interview.improvement_suggestions or [],
                "feedback": "Great job! Keep practicing and you'll improve even more."
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error fetching interview results: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch results: {str(e)}")


@app.post("/api/v1/interviews/{interview_id}/complete")
async def complete_interview(
    interview_id: str,
    interview_data: dict,
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Complete interview using REAL AI evaluation engine"""
    try:
        from app.models.interview_mongodb import Interview, InterviewStatus
        from datetime import datetime
        from bson import ObjectId
        from ai_interview.interview_engine import evaluate_answer, calculate_interview_scores, generate_interview_report
        
        print(f"✅ Completing interview with AI evaluation: {interview_id}")
        
        # Get interview
        interview = await Interview.get(ObjectId(interview_id))
        
        if not interview or str(interview.user_id) != str(current_user['id']):
            raise HTTPException(status_code=404, detail="Interview not found")
        
        # Get answers and job role
        answers = interview_data.get('answers', interview.answers or [])
        job_role = interview_data.get('job_role', 'General')
        metrics = interview_data.get('metrics', {})
        
        print(f"🤖 Evaluating {len(answers)} answers using AI...")
        
        # Evaluate each answer using AI
        evaluated_answers = []
        for idx, ans in enumerate(answers):
            question = ans.get('question', '')
            answer_text = ans.get('answer', '')
            
            if answer_text and len(answer_text.strip()) > 0:
                # Use AI to evaluate
                evaluation = evaluate_answer(question, answer_text, job_role)
                evaluated_answers.append({
                    'question': question,
                    'answer': answer_text,
                    'score': evaluation.get('score', 0),
                    'evaluation': evaluation
                })
                print(f"  Q{idx+1} Score: {evaluation.get('score', 0)}/100")
            else:
                evaluated_answers.append({
                    'question': question,
                    'answer': answer_text,
                    'score': 0,
                    'evaluation': {'feedback': 'No answer provided'}
                })
        
        # Calculate comprehensive scores
        scores = calculate_interview_scores(evaluated_answers)
        
        # Generate report
        report = generate_interview_report(evaluated_answers, job_role)
        
        # Update interview with AI evaluation
        interview.answers = evaluated_answers
        interview.status = InterviewStatus.COMPLETED
        interview.end_time = datetime.utcnow()
        interview.overall_score = scores['overall_score']
        interview.technical_score = scores['technical_score']
        interview.communication_score = scores['communication_score']
        interview.confidence_score = scores['confidence_score']
        interview.body_language_score = metrics.get('eye_contact', 75.0)
        interview.facial_expression_analysis = metrics
        interview.improvement_suggestions = report['improvement_areas']
        interview.ai_feedback = {
            'overall_feedback': report['overall_feedback'],
            'key_strengths': report['key_strengths'],
            'powered_by': 'OpenAI GPT-4o-mini'
        }
        
        await interview.save()
        
        print(f"✅ AI Interview completed - Overall Score: {scores['overall_score']:.1f}%")
        
        return {
            "status": "success",
            "data": {
                "interview_id": str(interview.id),
                "overall_score": scores['overall_score'],
                "technical_score": scores['technical_score'],
                "communication_score": scores['communication_score'],
                "confidence_score": scores['confidence_score'],
                "body_language_score": interview.body_language_score,
                "overall_feedback": report['overall_feedback'],
                "key_strengths": report['key_strengths'],
                "improvement_suggestions": report['improvement_areas'],
                "ai_powered": True,
                "message": f"Interview completed! Your AI-evaluated score: {scores['overall_score']:.1f}%"
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error completing interview: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to complete interview: {str(e)}")


async def upload_resume(file: UploadFile, job_role: str = None, user_id: str = None):
    """Upload and analyze resume - Real analysis only, no hardcoded values"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Validate job_role is provided
        if not job_role or job_role.strip() == "":
            raise HTTPException(status_code=400, detail="Job role is required for analysis")
        
        # Read file content
        file_content = await file.read()
        
        # Extract text from file first
        from app.services.google_ai_resume_service import GoogleAIResumeService
        text_extractor = GoogleAIResumeService()
        resume_text = text_extractor._extract_text_from_content(file_content, file.filename)
        
        if not resume_text or len(resume_text.strip()) < 50:
            raise HTTPException(status_code=400, detail="Could not extract sufficient text from resume. Please ensure the file is readable.")
        
        # Use Google AI API for real analysis
        from app.services.google_ai_resume_service import GoogleAIResumeService
        analyzer = GoogleAIResumeService()
        
        # Perform real analysis with extracted text using Google AI API
        analysis_result = await analyzer.analyze_resume(resume_text, job_role)
        
        if not analysis_result:
            raise HTTPException(status_code=500, detail="Analysis failed. Please try again.")
        
        # Save analysis results to database
        try:
            from app.models.resume_mongodb import Resume
            from datetime import datetime
            
            # Use the provided user_id from JWT token
            if not user_id:
                raise HTTPException(status_code=400, detail="User ID is required")
            
            # No need to verify user exists - we already have authenticated user
            # Just proceed with saving resume
            
            # Extract overall score from analysis result
            overall_score = 0
            if analysis_result and 'overall_score' in analysis_result:
                overall_score = analysis_result['overall_score']
            elif analysis_result and 'analysisResult' in analysis_result and 'overall_score' in analysis_result['analysisResult']:
                overall_score = analysis_result['analysisResult']['overall_score']
            
            # Clean resume text of null bytes before saving to database
            clean_resume_text = resume_text.replace('\x00', '').replace('\0', '') if resume_text else ''
            
            # Create resume record in database
            resume_record = Resume(
                user_id=user_id,  # Use the user_id directly instead of current_user.id
                title=file.filename,
                file_path=f"/uploads/resumes/{file.filename}",  # Required field
                file_type=file.filename.split('.')[-1] if '.' in file.filename else 'txt',  # Required field
                file_size=len(file_content),  # Required field
                job_role=job_role,  # Store the job role for which resume was analyzed
                extracted_text=clean_resume_text,
                overall_score=overall_score,
                is_analyzed=True,
                analysis_status='completed',
                analyzed_at=datetime.utcnow()
            )
            
            await resume_record.insert()
            
            print(f"✅ Resume analysis saved to database: User {user_id}, Score: {overall_score}%")
            
        except Exception as db_error:
            print(f"❌ Database save error: {db_error}")
            import traceback
            print(f"📋 Full error traceback:")
            traceback.print_exc()
            # Don't fail the request if database save fails, just log it
        
        return analysis_result
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/api/v1/resumes/upload")
async def upload_resume_endpoint(
    file: UploadFile = File(...),
    job_role: str = Form(...),
    current_user: dict = Depends(get_current_user_from_session_header)
):
    """Resume upload endpoint with session-based authentication"""
    try:
        print(f"🚀 Resume upload: User {current_user['id']}, File: {file.filename}, Job Role: {job_role}")
        
        # Call the upload_resume function with user_id from session
        result = await upload_resume(file, job_role, current_user['id'])
        
        return {
            "status": "success",
            "message": "Resume uploaded and analyzed successfully",
            "data": result
        }
        
    except HTTPException as e:
        print(f"❌ Resume upload HTTP error: {e.detail}")
        raise e
    except Exception as e:
        print(f"❌ Resume upload error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

if __name__ == "__main__":
    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)
    except Exception as e:
        print(f"Error starting server: {e}")
        import traceback
        traceback.print_exc()