"""
MongoDB database connection for auth module using Beanie ODM
"""
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings
import logging

logger = logging.getLogger(__name__)

# Global MongoDB client
mongodb_client: AsyncIOMotorClient = None

async def init_mongodb():
    """Initialize MongoDB connection and Beanie for auth module"""
    global mongodb_client
    
    try:
        # Create Motor client with SSL compatibility for Python 3.13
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
        
        # Import all document models from auth (already converted to MongoDB)
        from .models import User, Admin, RefreshToken, EmailSettings, EmailVerificationToken
        
        # Initialize Beanie with document models
        await init_beanie(
            database=database,
            document_models=[
                User,
                Admin,
                RefreshToken,
                EmailSettings,
                EmailVerificationToken,
            ]
        )
        
        logger.info(f"✅ Auth MongoDB connected: {settings.MONGODB_DB_NAME}")
        return database
        
    except Exception as e:
        logger.error(f"❌ Auth MongoDB connection error: {e}")
        raise

async def close_mongodb():
    """Close MongoDB connection"""
    global mongodb_client
    if mongodb_client:
        mongodb_client.close()
        logger.info("✅ Auth MongoDB connection closed")

def get_database():
    """Get MongoDB database instance"""
    if mongodb_client is None:
        raise RuntimeError("MongoDB not initialized. Call init_mongodb() first.")
    return mongodb_client[settings.MONGODB_DB_NAME]

