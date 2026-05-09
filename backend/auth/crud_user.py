# File: auth/crud_user.py
"""
MongoDB CRUD operations for User using Beanie ODM
"""
from typing import Optional
from fastapi import HTTPException, status
from .models_mongodb import User, RefreshToken, EmailVerificationToken
from .security import create_refresh_token, create_email_verification_token
from datetime import datetime, timedelta
from .config import settings

class UserCRUD:
    async def create_user(self, email: str, password: str, full_name: str, username: str = None, is_verified: bool = False) -> User:
        """Create a new user"""
        # Use provided username or generate from email (before @ symbol)
        if not username:
            username = email.split('@')[0]
        
        from .security import hash_password
        user = User(
            email=email,
            username=username,
            full_name=full_name,
            is_active=True,
            is_verified=is_verified,
            role="user",
            hashed_password=hash_password(password)
        )
        await user.insert()
        return user
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return await User.find_one(User.email == email)
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return await User.find_one(User.username == username)
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return await User.get(user_id)
    
    async def verify_user_email(self, user_id: str) -> bool:
        """Mark user email as verified"""
        user = await self.get_user_by_id(user_id)
        if user:
            user.is_verified = True
            await user.save()
            return True
        return False
    
    async def update_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp"""
        user = await self.get_user_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow()
            await user.save()
            return True
        return False
    
    async def create_refresh_token_doc(self, user_id: str) -> str:
        """Create and store refresh token for user"""
        # Revoke existing tokens
        await RefreshToken.find(
            RefreshToken.user_id == user_id,
            RefreshToken.user_type == "user"
        ).update({"$set": {"is_revoked": True}})
        
        # Create new token
        token_data = {"sub": str(user_id), "user_type": "user"}
        refresh_token = create_refresh_token(token_data)
        
        # Store in database
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        db_token = RefreshToken(
            token=refresh_token,
            user_id=user_id,
            user_type="user",
            expires_at=expires_at
        )
        await db_token.insert()
        
        return refresh_token
    
    async def revoke_refresh_token(self, token: str) -> bool:
        """Revoke a refresh token"""
        db_token = await RefreshToken.find_one(RefreshToken.token == token)
        if db_token:
            db_token.is_revoked = True
            await db_token.save()
            return True
        return False
    
    async def verify_refresh_token(self, token: str) -> Optional[str]:
        """Verify refresh token and return user ID"""
        db_token = await RefreshToken.find_one(
            RefreshToken.token == token,
            RefreshToken.is_revoked == False,
            RefreshToken.expires_at > datetime.utcnow()
        )
        
        if db_token and db_token.user_type == "user":
            return db_token.user_id
        return None
    
    async def create_email_verification_token(self, email: str) -> str:
        """Create email verification token with rate limiting"""
        # Check for recent verification attempts (rate limiting)
        recent_attempts = await EmailVerificationToken.find(
            EmailVerificationToken.email == email,
            EmailVerificationToken.user_type == "user",
            EmailVerificationToken.created_at > datetime.utcnow() - timedelta(seconds=30)
        ).count()
        
        if recent_attempts > 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Please wait 30 seconds before requesting another verification email"
            )
        
        # Remove existing tokens for this email
        await EmailVerificationToken.find(
            EmailVerificationToken.email == email,
            EmailVerificationToken.user_type == "user"
        ).delete()
        
        # Create new token
        token = create_email_verification_token(email, "user")
        
        # Store in database
        expires_at = datetime.utcnow() + timedelta(minutes=5)  # 5 minutes expiry
        db_token = EmailVerificationToken(
            token=token,
            email=email,
            user_type="user",
            expires_at=expires_at
        )
        await db_token.insert()
        
        return token
    
    async def verify_email_token(self, token: str) -> Optional[str]:
        """Verify email verification token and return email"""
        db_token = await EmailVerificationToken.find_one(
            EmailVerificationToken.token == token,
            EmailVerificationToken.is_used == False,
            EmailVerificationToken.expires_at > datetime.utcnow(),
            EmailVerificationToken.user_type == "user"
        )
        
        if db_token:
            db_token.is_revoked = True
            await db_token.save()
            return db_token.email
        return None

user_crud = UserCRUD()
