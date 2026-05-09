#!/usr/bin/env python3
"""
Environment Configuration for Email and Database
"""
import os

# Environment Configuration
ENV_CONFIG = {
    # Database - MongoDB Atlas
    "MONGODB_URL": "mongodb+srv://<username>:<password>@<cluster-host>/<db>?retryWrites=true&w=majority",
    "MONGODB_DB_NAME": "ai_interview_db",
    
    # Security
    "SECRET_KEY": "your-secret-key-change-in-production-12345",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "15",
    "REFRESH_TOKEN_EXPIRE_DAYS": "14",
    
    # Admin
    "ADMIN_INVITE_CODE": "ADMIN2024",
    
    # Email Configuration (Gmail SMTP)
    "SMTP_HOST": "smtp.gmail.com",
    "SMTP_PORT": "587",
    "SMTP_USER": "your-email@gmail.com",
    "SMTP_PASSWORD": "your-app-password",
    "SMTP_TLS": "true",
    "FROM_EMAIL": "your-email@gmail.com",
    
    # Frontend
    "FRONTEND_URL": "http://192.168.56.1:3000",
    
    # CORS
    "CORS_ORIGINS": '["http://localhost:3000", "http://127.0.0.1:3000", "http://192.168.56.1:3000", "http://localhost:5173", "http://127.0.0.1:5173"]',
    
    # Google Generative AI API
    "GOOGLE_AI_API_KEY": "your-google-ai-api-key",
    
    # OpenAI API for Interview AI Model
    "OPENAI_API_KEY": "your-openai-api-key"
}

def get_env_config():
    """Get environment configuration"""
    return ENV_CONFIG

def set_environment_variables():
    """Set environment variables from config"""
    for key, value in ENV_CONFIG.items():
        os.environ[key] = value
    print("[OK] Environment variables set from config_env.py")

def print_setup_instructions():
    """Print setup instructions"""
    print("\n" + "="*60)
    print("[INFO] EMAIL SETUP INSTRUCTIONS")
    print("="*60)
    print("\n1. Update config_env.py with your email credentials:")
    print("   - SMTP_USER: your-email@gmail.com")
    print("   - SMTP_PASSWORD: your-app-password")
    print("   - FROM_EMAIL: your-email@gmail.com")
    print("\n2. Gmail Setup:")
    print("   - Go to Google Account Settings")
    print("   - Enable 2-Factor Authentication")
    print("   - Generate App Password")
    print("   - Use App Password (not your regular password)")
    print("\n3. Alternative Email Providers:")
    print("   - Outlook: smtp-mail.outlook.com:587")
    print("   - Yahoo: smtp.mail.yahoo.com:587")
    print("="*60)

if __name__ == "__main__":
    print_setup_instructions()
