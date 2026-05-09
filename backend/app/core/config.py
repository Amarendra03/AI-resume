from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists)
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    print("Using environment variables and defaults...")

class Settings(BaseSettings):
    # Database - MongoDB Atlas
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb+srv://<username>:<password>@<cluster-host>/")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "ai_interview_db")
    # Keep DATABASE_URL for backward compatibility (deprecated)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mongodb+srv://<username>:<password>@<cluster-host>/ai_interview_db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "your-jwt-secret-key-here-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000,http://192.168.56.1:3000,http://localhost:5173")
    
    # AI Services
    HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "")
    GOOGLE_AI_API_KEY: str = os.getenv("GOOGLE_AI_API_KEY", "")
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    GOOGLE_CLOUD_CREDENTIALS: Optional[str] = os.getenv("GOOGLE_CLOUD_CREDENTIALS")
    GOOGLE_CLOUD_PROJECT_ID: Optional[str] = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
    
    # Redis for caching and Celery (optional for development)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # File Storage
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "10485760")) # 10MB
    ALLOWED_FILE_TYPES: str = os.getenv("ALLOWED_FILE_TYPES", "pdf,doc,docx,txt")
    
    # Video/Audio Processing
    VIDEO_UPLOAD_DIR: str = os.getenv("VIDEO_UPLOAD_DIR", "video_uploads")
    AUDIO_UPLOAD_DIR: str = os.getenv("AUDIO_UPLOAD_DIR", "audio_uploads")
    MAX_VIDEO_SIZE: int = int(os.getenv("MAX_VIDEO_SIZE", "104857600")) # 100MB
    MAX_AUDIO_SIZE: int = int(os.getenv("MAX_AUDIO_SIZE", "52428800"))  # 50MB
    
    # Email Configuration
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    SMTP_TLS: bool = os.getenv("SMTP_TLS", "true").lower() == "true"
    
    # AWS S3 (for file storage in production)
    AWS_ACCESS_KEY_ID: Optional[str] = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    AWS_S3_BUCKET: Optional[str] = os.getenv("AWS_S3_BUCKET")
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # AI Model Settings
    HUGGINGFACE_MODEL_NAME: str = os.getenv("HUGGINGFACE_MODEL_NAME", "distilgpt2")
    HUGGINGFACE_RESUME_MODEL: str = os.getenv("HUGGINGFACE_RESUME_MODEL", "distilgpt2")
    HUGGINGFACE_INTERVIEW_MODEL: str = os.getenv("HUGGINGFACE_INTERVIEW_MODEL", "distilgpt2")
    AI_MODEL_NAME: str = os.getenv("AI_MODEL_NAME", "gpt-3.5-turbo")
    AI_MAX_TOKENS: int = int(os.getenv("AI_MAX_TOKENS", "2000"))
    AI_TEMPERATURE: float = float(os.getenv("AI_TEMPERATURE", "0.7"))
    
    # Interview Settings
    MAX_INTERVIEW_DURATION: int = int(os.getenv("MAX_INTERVIEW_DURATION", "30")) # minutes
    QUESTIONS_PER_SESSION: int = int(os.getenv("QUESTIONS_PER_SESSION", "5"))
    
    # Gamification
    POINTS_PER_INTERVIEW: int = int(os.getenv("POINTS_PER_INTERVIEW", "100"))
    POINTS_PER_RESUME_UPLOAD: int = int(os.getenv("POINTS_PER_RESUME_UPLOAD", "50"))
    BADGE_THRESHOLDS: dict = {
        "beginner": int(os.getenv("BADGE_BEGINNER", "100")),
        "intermediate": int(os.getenv("BADGE_INTERMEDIATE", "500")),
        "advanced": int(os.getenv("BADGE_ADVANCED", "1000")),
        "expert": int(os.getenv("BADGE_EXPERT", "2000"))
    }
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Allow extra fields from .env file

settings = Settings()
