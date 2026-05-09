from typing import Optional, Dict, Any
from app.models.user_mongodb import User
from app.core.security import verify_password, create_access_token, decode_token, hash_password
from app.schemas.auth import LoginIn, RegisterIn
from fastapi import HTTPException, status
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self):
        pass
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        try:
            user = await User.find_one(User.email == email)
            if not user:
                logger.error(f"User not found for email: {email}")
                return None
            
            # Use the security module's verify_password function
            from app.core.security import verify_password
            if not verify_password(password, user.hashed_password):
                logger.error(f"Password verification failed for user: {email}")
                return None
                
            return user
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return None
    
    async def create_user(self, user_data: RegisterIn) -> User:
        """Create a new user"""
        try:
            # Check if email already exists
            existing_user = await User.find_one(User.email == user_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            
            # Check if username already exists
            existing_username = await User.find_one(User.username == user_data.username)
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
            
            # Create new user with hashed password
            user = User(
                email=user_data.email,
                username=user_data.username,
                full_name=user_data.full_name
            )
            user.set_password(user_data.password)
            
            await user.insert()
            
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"User creation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            return await User.get(user_id)
        except Exception as e:
            logger.error(f"Error getting user by ID: {str(e)}")
            return None
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            return await User.find_one(User.email == email)
        except Exception as e:
            logger.error(f"Error getting user by email: {str(e)}")
            return None
    
    async def update_user_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp"""
        try:
            user = await User.get(user_id)
            if user:
                user.last_login = datetime.utcnow()
                await user.save()
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating last login: {str(e)}")
            return False
    
    async def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate JWT token and return payload"""
        try:
            payload = decode_token(token)
            return payload
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            return None
    
    async def get_current_user_from_token(self, token: str) -> Optional[User]:
        """Get current user from JWT token"""
        try:
            payload = await self.validate_token(token)
            if not payload:
                return None
            
            user_id = payload.get("sub")
            if not user_id:
                return None
            
            return await self.get_user_by_id(str(user_id))
        except Exception as e:
            logger.error(f"Error getting user from token: {str(e)}")
            return None

# Standalone function for dependency injection
async def get_current_user(token: str) -> Optional[User]:
    """Get current user from JWT token - for dependency injection"""
    auth_service = AuthService()
    return await auth_service.get_current_user_from_token(token)
