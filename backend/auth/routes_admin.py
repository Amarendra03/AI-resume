# File: auth/routes_admin.py
from fastapi import APIRouter, Depends, HTTPException, status
# MongoDB - No SQLAlchemy Session needed
# from sqlalchemy.orm import Session  # Deprecated
from .schemas_admin import (
    AdminSignup, AdminLogin, AdminResponse, AdminTokenResponse,
    AdminRefreshTokenRequest, AdminMessageResponse
)
from .models import Admin
from .crud_admin import admin_crud
from .security import create_access_token
from .deps import get_current_admin
from .config import settings

router = APIRouter(prefix="/api/v1/auth/admin", tags=["Admin Authentication"])

@router.post("/signup", response_model=AdminTokenResponse, status_code=201)
async def admin_signup(admin_data: AdminSignup):
    """Admin signup with invite code and email verification"""
    # Check if admin already exists (MongoDB)
    existing_admin = await Admin.find_one(Admin.email == admin_data.email)
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create admin (MongoDB)
    from .security import hash_password
    admin = Admin(
        email=admin_data.email,
        full_name=admin_data.full_name,
        role="admin",
        hashed_password=hash_password(admin_data.password)
    )
    await admin.insert()
    
    # Create tokens immediately (no email verification needed)
    access_token = create_access_token(data={"sub": str(admin.id), "role": admin.role})
    refresh_token = "temp_refresh_token"  # TODO: Implement refresh token
    
    return AdminTokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=900,  # 15 minutes
        admin=AdminResponse(
            id=str(admin.id),
            email=admin.email,
            full_name=admin.full_name,
            is_active=admin.is_active,
            is_verified=admin.is_verified,
            role=admin.role,
            created_at=admin.created_at.isoformat() if admin.created_at else None,
            last_login=admin.last_login.isoformat() if admin.last_login else None
        )
    )

# Email verification removed for admin - not needed

@router.post("/login", response_model=AdminTokenResponse)
async def admin_login(login_data: AdminLogin):
    """Admin login"""
    # Get admin (MongoDB)
    admin = await Admin.find_one(Admin.email == login_data.email)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not admin.verify_password(login_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if admin is active
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Update last login (MongoDB)
    from datetime import datetime
    admin.last_login = datetime.utcnow()
    await admin.save()
    
    # Create tokens
    access_token = create_access_token(
        data={"sub": str(admin.id), "user_type": "admin"}
    )
    refresh_token = "temp_refresh_token"  # TODO: Implement refresh token
    
    return AdminTokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        admin=AdminResponse(
            id=str(admin.id),
            email=admin.email,
            full_name=admin.full_name,
            is_active=admin.is_active,
            is_verified=admin.is_verified,
            role=admin.role,
            created_at=admin.created_at.isoformat() if admin.created_at else None,
            last_login=admin.last_login.isoformat() if admin.last_login else None
        )
    )

@router.post("/refresh", response_model=AdminTokenResponse)
async def refresh_admin_token(
    token_data: AdminRefreshTokenRequest
):
    """Refresh admin access token"""
    # TODO: Implement refresh token verification for MongoDB
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Refresh token not yet implemented for MongoDB"
    )

@router.post("/logout", response_model=AdminMessageResponse)
async def admin_logout(
    token_data: AdminRefreshTokenRequest
):
    """Admin logout - revoke refresh token"""
    # TODO: Implement refresh token revocation for MongoDB
    return AdminMessageResponse(
        message="Logged out successfully"
    )

@router.get("/me", response_model=AdminResponse)
async def get_current_admin_info(current_admin: Admin = Depends(get_current_admin)):
    """Get current admin information"""
    return AdminResponse(
        id=str(current_admin.id),
        email=current_admin.email,
        full_name=current_admin.full_name,
        is_active=current_admin.is_active,
        is_verified=current_admin.is_verified,
        role=current_admin.role,
        created_at=current_admin.created_at.isoformat() if current_admin.created_at else None,
        last_login=current_admin.last_login.isoformat() if current_admin.last_login else None
    )
