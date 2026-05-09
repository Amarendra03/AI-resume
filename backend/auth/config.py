# File: auth/config.py
import os
import sys
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Try to load from .env first, then fallback to config_env.py
load_dotenv()

# Try to import and use config_env.py if .env is not available
try:
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config_env import get_env_config, set_environment_variables
    env_config = get_env_config()
    set_environment_variables()
except ImportError:
    env_config = {}

class Settings(BaseSettings):
    # Database - MongoDB Atlas
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb+srv://ai_interview_db:nikhil123@cluster0.vy35m6w.mongodb.net/")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "ai_interview_db")
    # Keep DATABASE_URL for backward compatibility (deprecated)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mongodb+srv://ai_interview_db:nikhil123@cluster0.vy35m6w.mongodb.net/ai_interview_db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "14"))
    
    # Admin
    ADMIN_INVITE_CODE: str = os.getenv("ADMIN_INVITE_CODE", "ADMIN2024")
    
    # Email
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "your-email@gmail.com")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "your-app-password")
    SMTP_TLS: bool = os.getenv("SMTP_TLS", "true").lower() == "true"
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "your-email@gmail.com")
    
    # Frontend
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]
    
    # API Keys
    HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "")
    GOOGLE_AI_API_KEY: str = os.getenv("GOOGLE_AI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    JWT_SECRET: str = os.getenv("JWT_SECRET", "your-jwt-secret-key-here-change-in-production")
    
    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
