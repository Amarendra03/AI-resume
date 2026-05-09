"""
MongoDB database connection using Beanie ODM
"""
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Global MongoDB client
mongodb_client: AsyncIOMotorClient = None

async def init_mongodb():
    """Initialize MongoDB connection and Beanie"""
    global mongodb_client
    
    try:
        # SSL context for Python 3.13 compatibility
        import ssl
        import certifi
        
        # Create Motor client with SSL disabled for development
        # For production, properly configure SSL certificates
        mongodb_client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            maxPoolSize=10,
            minPoolSize=1,
            tlsAllowInvalidCertificates=True,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000
        )
        
        # Get database
        database = mongodb_client[settings.MONGODB_DB_NAME]
        
        # Import all document models (MongoDB versions)
        from app.models.user_mongodb import User
        from app.models.admin_mongodb import Admin
        from app.models.resume_mongodb import Resume
        from app.models.interview_mongodb import Interview, InterviewQuestion, InterviewSession
        from app.models.report_mongodb import Report
        from app.models.gamification_mongodb import UserProgress, Achievement, Badge, UserBadge, UserAchievement
        from app.models.community_mongodb import Post, Comment
        
        # Initialize Beanie with document models
        await init_beanie(
            database=database,
            document_models=[
                User,
                Admin,
                Resume,
                Interview,
                Report,
                UserProgress,
                Achievement,
                Badge,
                Post,
                Comment,
            ]
        )
        
        logger.info(f"✅ MongoDB connected: {settings.MONGODB_DB_NAME}")
        return database
        
    except Exception as e:
        logger.error(f"❌ MongoDB connection error: {e}")
        raise

async def close_mongodb():
    """Close MongoDB connection"""
    global mongodb_client
    if mongodb_client:
        mongodb_client.close()
        logger.info("✅ MongoDB connection closed")

def get_database():
    """Get MongoDB database instance"""
    if mongodb_client is None:
        raise RuntimeError("MongoDB not initialized. Call init_mongodb() first.")
    return mongodb_client[settings.MONGODB_DB_NAME]

