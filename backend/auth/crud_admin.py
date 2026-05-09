# File: auth/crud_admin.py
"""
MongoDB CRUD operations for Admin using Beanie ODM
"""
from typing import Optional
from fastapi import HTTPException, status
from .models_mongodb import Admin, RefreshToken, EmailVerificationToken
from .security import create_refresh_token
from datetime import datetime, timedelta
from .config import settings

class AdminCRUD:
    async def create_admin(self, email: str, password: str, full_name: str) -> Admin:
        """Create a new admin"""
        # Generate username from email
        username = email.split('@')[0]
        
        from .security import hash_password
        admin = Admin(
            email=email,
            username=username,
            full_name=full_name,
            is_active=True,
            is_verified=True,  # Admin doesn't need email verification
            role="admin",
            hashed_password=hash_password(password)
        )
        await admin.insert()
        return admin
    
    async def get_admin_by_email(self, email: str) -> Optional[Admin]:
        """Get admin by email"""
        return await Admin.find_one(Admin.email == email)
    
    async def get_admin_by_id(self, admin_id: str) -> Optional[Admin]:
        """Get admin by ID"""
        return await Admin.get(admin_id)
    
    # Email verification removed for admin
    
    async def update_last_login(self, admin_id: str) -> bool:
        """Update admin's last login timestamp"""
        admin = await self.get_admin_by_id(admin_id)
        if admin:
            admin.last_login = datetime.utcnow()
            await admin.save()
            return True
        return False
    
    async def create_refresh_token_doc(self, admin_id: str) -> str:
        """Create and store refresh token for admin"""
        # Revoke existing tokens
        await RefreshToken.find(
            RefreshToken.user_id == admin_id,
            RefreshToken.user_type == "admin"
        ).update({"$set": {"is_revoked": True}})
        
        # Create new token
        token_data = {"sub": str(admin_id), "user_type": "admin"}
        refresh_token = create_refresh_token(token_data)
        
        # Store in database
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        db_token = RefreshToken(
            token=refresh_token,
            user_id=admin_id,
            user_type="admin",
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
        """Verify refresh token and return admin ID"""
        db_token = await RefreshToken.find_one(
            RefreshToken.token == token,
            RefreshToken.is_revoked == False,
            RefreshToken.expires_at > datetime.utcnow()
        )
        
        if db_token and db_token.user_type == "admin":
            return db_token.user_id
        return None
    
    # Email verification methods removed for admin

admin_crud = AdminCRUD()
