# File: auth/routes_user.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Form, Request
# MongoDB - No SQLAlchemy Session needed
# from sqlalchemy.orm import Session  # Deprecated
# from .database import get_db  # Deprecated - MongoDB uses Beanie directly
from .schemas_user import (
    UserSignup, UserLogin, UserResponse, TokenResponse, 
    RefreshTokenRequest, ResendVerificationRequest, MessageResponse
)
from .models import User
from .crud_user import user_crud
from .crud_email_settings import email_settings_crud
from .crud_email_verification import email_verification_crud
from .security import create_access_token, verify_email_token
from .email_service import email_service
from .deps import get_current_user
from datetime import timedelta, datetime
from .config import settings

router = APIRouter(prefix="/api/v1/auth/user", tags=["User Authentication"])

@router.post("/signup")
async def user_signup(user_data: UserSignup):
    """User signup with specific validation and JWT token generation"""
    try:
        # Check username and email separately for specific error messages (MongoDB)
        existing_username = await User.find_one(User.username == user_data.username)
        existing_email = await User.find_one(User.email == user_data.email)
        
        # Return specific error messages
        if existing_username and existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username and Email are not available"
            )
        elif existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is not available"
            )
        elif existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered"
            )
        
        # Check if email verification is required (MongoDB)
        from .models import EmailSettings
        email_setting = await EmailSettings.find_one(EmailSettings.setting_name == "requireEmailVerification")
        require_verification = email_setting.setting_value.lower() == "true" if email_setting else True
        
        # Create user with appropriate verification status (MongoDB)
        # Hash password first
        from .security import hash_password
        hashed_password = hash_password(user_data.password)
        
        user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            is_verified=not require_verification
        )
        await user.insert()
        
        # Generate JWT token for immediate authentication
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email},
            expires_delta=timedelta(minutes=60)  # 1 hour token
        )
        
        if require_verification:
            # Create email verification OTP (MongoDB)
            from .models import EmailVerificationToken
            import random
            otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])  # Generate 6-digit OTP
            verification_otp = EmailVerificationToken(
                user_id=str(user.id),  # MongoDB ObjectId as string
                email=user_data.email,
                otp=otp,
                expires_at=datetime.utcnow() + timedelta(minutes=15)  # OTP expires in 15 minutes
            )
            await verification_otp.insert()
            
            # Send verification email with OTP
            email_sent = email_service.send_verification_otp(user_data.email, otp, user_data.full_name)
            
            if email_sent:
                return {
                    "status": "success",
                    "message": "User registered successfully. Please check your email to verify your account.",
                    "requires_verification": True,
                    "user": {
                        "id": str(user.id),
                        "email": user.email,
                        "username": user.username,
                        "full_name": user.full_name
                    }
                }
            else:
                return {
                    "status": "success",
                    "message": "User registered successfully, but verification email could not be sent. Please contact support.",
                    "requires_verification": True,
                    "user": {
                        "id": str(user.id),
                        "email": user.email,
                        "username": user.username,
                        "full_name": user.full_name
                    }
                }
        else:
            return {
                "status": "success",
                "message": "User registered successfully. You can now login immediately.",
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "username": user.username,
                    "full_name": user.full_name
                }
            }
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error during signup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during signup"
        )

@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(
    email: str = Form(..., description="User email"),
    otp: str = Form(..., description="6-digit OTP code")
):
    """Verify user email with OTP"""
    try:
        # Verify OTP using MongoDB
        from .models import EmailVerificationToken
        verification_otp = await EmailVerificationToken.find_one(
            EmailVerificationToken.email == email,
            EmailVerificationToken.otp == otp,
            EmailVerificationToken.is_used == False
        )
        
        if not verification_otp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid OTP code"
            )
        
        # Increment attempts
        verification_otp.attempts += 1
        
        # Check if expired
        if verification_otp.expires_at < datetime.utcnow():
            await verification_otp.save()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP has expired. Please request a new one."
            )
        
        # Check if too many attempts
        if verification_otp.attempts > 5:
            await verification_otp.save()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Too many attempts. Please request a new OTP."
            )
        
        # Find user by ID (MongoDB ObjectId)
        from beanie import PydanticObjectId
        try:
            user = await User.get(PydanticObjectId(verification_otp.user_id))
        except:
            user = await User.find_one(User.id == verification_otp.user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.is_verified = True
        await user.save()
        
        verification_otp.is_used = True
        verification_otp.used_at = datetime.utcnow()
        await verification_otp.save()
        
        return MessageResponse(
            message="Email verified successfully. You can now login."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error verifying email: {str(e)}"
        )

@router.post("/login", response_model=TokenResponse)
async def user_login(request: Request, login_data: UserLogin):
    """User login"""
    # Get user (MongoDB)
    user = await User.find_one(User.email == login_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not user.verify_password(login_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Check if email is verified
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email not verified. Please check your email and verify your account."
        )
    
    # Update last login (MongoDB)
    user.last_login = datetime.utcnow()
    await user.save()
    
    # Create tokens
    access_token = create_access_token(
        data={"sub": str(user.id), "user_type": "user"}
    )
    # TODO: Implement refresh token creation for MongoDB
    refresh_token = "temp_refresh_token"  # Placeholder
    
    # Generate session ID and store it using main.py's create_session function
    from main import create_session
    
    # Prepare user data for session
    user_data = {
        "id": str(user.id),
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "role": "user",
        "is_active": user.is_active,
        "is_verified": user.is_verified
    }
    
    # Create session using main.py's function (ensures proper sync)
    session_id = create_session(request, user_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        session_id=session_id,
        user=UserResponse(
            id=str(user.id),
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            is_verified=user.is_verified,
            is_active=user.is_active,
            role="user"
        )
    )

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token_data: RefreshTokenRequest
):
    """Refresh access token"""
    # Verify refresh token (MongoDB)
    from .models import RefreshToken
    refresh_token_obj = await RefreshToken.find_one(
        RefreshToken.token == token_data.refresh_token,
        RefreshToken.is_revoked == False
    )
    if not refresh_token_obj or refresh_token_obj.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    # Get user (MongoDB)
    user = await User.get(refresh_token_obj.user_id)
    if not user or not user.is_active or not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # Create new access token
    access_token = create_access_token(
        data={"sub": str(user.id), "user_type": "user"}
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=token_data.refresh_token,  # Keep same refresh token
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.from_orm(user)
    )

@router.post("/logout", response_model=MessageResponse)
async def user_logout(
    token_data: RefreshTokenRequest
):
    """User logout - revoke refresh token"""
    # Revoke refresh token (MongoDB)
    from .models import RefreshToken
    refresh_token_obj = await RefreshToken.find_one(RefreshToken.token == token_data.refresh_token)
    if refresh_token_obj:
        refresh_token_obj.is_revoked = True
        await refresh_token_obj.save()
    
    return MessageResponse(
        message="Logged out successfully"
    )

@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(
    request: ResendVerificationRequest
):
    """Resend email verification"""
    # Check if user exists (MongoDB)
    user = await User.find_one(User.email == request.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if already verified
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified"
        )
    
    # Delete any existing OTPs for this user
    from .models import EmailVerificationToken
    await EmailVerificationToken.find(EmailVerificationToken.email == request.email).delete()
    
    # Create new verification OTP (MongoDB)
    import random
    otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])  # Generate 6-digit OTP
    verification_otp = EmailVerificationToken(
        user_id=str(user.id),
        email=request.email,
        otp=otp,
        expires_at=datetime.utcnow() + timedelta(minutes=15)  # OTP expires in 15 minutes
    )
    await verification_otp.insert()
    
    # Send verification email with OTP
    email_service.send_verification_otp(request.email, otp, user.full_name)
    
    return MessageResponse(
        message="Verification OTP sent successfully to your email"
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        is_verified=current_user.is_verified,
        is_active=current_user.is_active
    )
