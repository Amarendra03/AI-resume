# MongoDB - Import MongoDB models instead of SQLAlchemy
# from app.db.base import Base  # Deprecated - MongoDB uses Beanie

# Import MongoDB models
from .user_mongodb import User
from .admin_mongodb import Admin
from .resume_mongodb import Resume
from .report_mongodb import Report
from .interview_mongodb import Interview
from .gamification_mongodb import Badge, UserBadge, Achievement
from .community_mongodb import Post as Community

__all__ = [
    # "Base",  # Deprecated
    "User",
    "Admin",
    "Resume",
    "Report",
    "Interview",
    "Badge",
    "UserBadge",
    "Achievement",
    "Community",
]
