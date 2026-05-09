# File: auth/models_email_settings.py
# DEPRECATED: This model is now in auth/models.py (MongoDB version)
# Keeping for backward compatibility only
# from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
# from sqlalchemy.sql import func
# from .database import Base  # Deprecated - MongoDB uses Beanie

class EmailSettings(Base):
    """Global email settings model for admin control"""
    __tablename__ = "email_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    setting_name = Column(String(100), unique=True, index=True, nullable=False)
    setting_value = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    updated_by = Column(Integer, nullable=True)  # Admin ID who updated this setting
    
    def __repr__(self):
        return f"<EmailSettings(name='{self.setting_name}', value='{self.setting_value}')>"
