# File: auth/create_tables.py
"""
Database table creation script for email verification system
Run this script to create the new tables in your database
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.database import engine
from auth.base import Base
from auth.crud_email_settings import email_settings_crud

# Import all models to ensure they are registered with Base
from auth.models import Admin, User, RefreshToken, EmailSettings, EmailVerificationToken

def create_tables():
    """Create all database tables"""
    try:
        print("🔄 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        
        # Initialize default email settings
        print("🔄 Initializing default email settings...")
        from auth.database import SessionLocal
        db = SessionLocal()
        try:
            email_settings_crud.initialize_default_settings(db)
            print("✅ Default email settings initialized!")
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Error creating tables: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = create_tables()
    if success:
        print("\n🎉 Email verification system setup completed!")
        print("📧 Email verification is now configurable from the admin dashboard.")
    else:
        print("\n💥 Setup failed. Please check the error messages above.")
