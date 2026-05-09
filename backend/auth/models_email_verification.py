# File: auth/models_email_verification.py
# DEPRECATED: This model is now in auth/models.py (MongoDB version)
# Keeping for backward compatibility only
# from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
# from sqlalchemy.sql import func
# from sqlalchemy.orm import relationship
# from .database import Base  # Deprecated - MongoDB uses Beanie

class EmailVerificationToken(Base):
    """Email verification token model for user email verification"""
    __tablename__ = "email_verification_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String(255), unique=True, index=True, nullable=False)
    is_used = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    used_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="email_verification_tokens")
    
    def is_expired(self) -> bool:
        """Check if the token is expired"""
        from datetime import datetime
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if the token is valid (not used and not expired)"""
        return not self.is_used and not self.is_expired()
    
    def __repr__(self):
        return f"<EmailVerificationToken(user_id={self.user_id}, token='{self.token[:10]}...', is_used={self.is_used})>"
