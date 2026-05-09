# File: auth/crud_email_verification.py
"""
MongoDB CRUD operations for Email Verification using Beanie ODM
"""
from typing import Optional
from datetime import datetime, timedelta
import secrets
from .models_mongodb import EmailVerificationToken, User
from .crud_email_settings import email_settings_crud

class EmailVerificationCRUD:
    async def create_verification_token(self, user_id: str) -> str:
        """Create a new email verification token for a user"""
        # Get expiry hours from settings
        expiry_hours = await email_settings_crud.get_setting_value("emailVerificationExpiry", 24)
        
        # Generate secure token
        token = secrets.token_urlsafe(32)
        
        # Calculate expiry time
        expires_at = datetime.utcnow() + timedelta(hours=expiry_hours)
        
        # Create token record
        verification_token = EmailVerificationToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        
        await verification_token.insert()
        
        return token
    
    async def verify_token(self, token: str) -> Optional[User]:
        """Verify email verification token and mark user as verified"""
        verification_token = await EmailVerificationToken.find_one(
            EmailVerificationToken.token == token,
            EmailVerificationToken.is_used == False
        )
        
        if not verification_token:
            return None
        
        # Check if token is expired
        if verification_token.expires_at < datetime.utcnow():
            return None
        
        # Get user
        user = await User.get(verification_token.user_id)
        if not user:
            return None
        
        # Mark user as verified
        user.is_verified = True
        await user.save()
        
        # Mark token as used
        verification_token.is_used = True
        verification_token.used_at = datetime.utcnow()
        await verification_token.save()
        
        return user
    
    async def get_user_verification_tokens(self, user_id: str) -> list:
        """Get all verification tokens for a user"""
        return await EmailVerificationToken.find(
            EmailVerificationToken.user_id == user_id
        ).to_list()
    
    async def cleanup_expired_tokens(self) -> int:
        """Clean up expired verification tokens"""
        expired_tokens = await EmailVerificationToken.find(
            EmailVerificationToken.expires_at < datetime.utcnow()
        ).to_list()
        
        count = len(expired_tokens)
        for token in expired_tokens:
            await token.delete()
        
        return count
    
    async def revoke_user_tokens(self, user_id: str) -> None:
        """Revoke all verification tokens for a user"""
        await EmailVerificationToken.find(
            EmailVerificationToken.user_id == user_id,
            EmailVerificationToken.is_used == False
        ).update({"$set": {"is_used": True, "used_at": datetime.utcnow()}})

# Create global instance
email_verification_crud = EmailVerificationCRUD()
