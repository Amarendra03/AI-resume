# File: auth/routes_email_settings.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
# from .database import get_db  # Deprecated - MongoDB uses Beanie directly
from .crud_email_settings import email_settings_crud
from .deps import get_current_admin
from .models import Admin
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter(prefix="/api/v1/admin/email-settings", tags=["Email Settings"])

class EmailSettingsResponse(BaseModel):
    settings: Dict[str, Any]
    message: str

class UpdateEmailSettingRequest(BaseModel):
    setting_name: str
    setting_value: Any
    description: str = None

@router.get("/", response_model=EmailSettingsResponse)
async def get_email_settings(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Get all email settings (Admin only)"""
    try:
        # Initialize default settings if they don't exist
        email_settings_crud.initialize_default_settings(db)
        
        # Get all settings
        settings = email_settings_crud.get_all_settings(db)
        
        return EmailSettingsResponse(
            settings=settings,
            message="Email settings retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve email settings: {str(e)}"
        )

@router.put("/update", response_model=EmailSettingsResponse)
async def update_email_setting(
    request: UpdateEmailSettingRequest,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update a specific email setting (Admin only)"""
    try:
        # Validate setting name
        valid_settings = ["requireEmailVerification", "emailVerificationExpiry", "smtpEnabled"]
        if request.setting_name not in valid_settings:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid setting name. Valid settings: {valid_settings}"
            )
        
        # Update the setting
        email_settings_crud.set_setting(
            db=db,
            setting_name=request.setting_name,
            setting_value=request.setting_value,
            description=request.description,
            updated_by=current_admin.id
        )
        
        # Get updated settings
        settings = email_settings_crud.get_all_settings(db)
        
        return EmailSettingsResponse(
            settings=settings,
            message=f"Setting '{request.setting_name}' updated successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update email setting: {str(e)}"
        )

@router.put("/toggle-email-verification", response_model=EmailSettingsResponse)
async def toggle_email_verification(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Toggle email verification requirement (Admin only)"""
    try:
        # Get current setting
        current_value = email_settings_crud.get_setting_value(db, "requireEmailVerification", True)
        
        # Toggle the value
        new_value = not current_value
        
        # Update the setting
        email_settings_crud.set_setting(
            db=db,
            setting_name="requireEmailVerification",
            setting_value=new_value,
            description="Require email verification for new user signups",
            updated_by=current_admin.id
        )
        
        # Get updated settings
        settings = email_settings_crud.get_all_settings(db)
        
        status_text = "enabled" if new_value else "disabled"
        return EmailSettingsResponse(
            settings=settings,
            message=f"Email verification {status_text} successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to toggle email verification: {str(e)}"
        )

@router.post("/initialize", response_model=EmailSettingsResponse)
async def initialize_email_settings(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Initialize default email settings (Admin only)"""
    try:
        # Initialize default settings
        email_settings_crud.initialize_default_settings(db)
        
        # Get all settings
        settings = email_settings_crud.get_all_settings(db)
        
        return EmailSettingsResponse(
            settings=settings,
            message="Default email settings initialized successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize email settings: {str(e)}"
        )
