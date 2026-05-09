from fastapi import APIRouter, Depends, HTTPException, status, Response, Header
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user_mongodb import User
from app.core.security import hash_password, create_access_token
from app.schemas.auth import RegisterIn, TokenOut, LoginIn
from app.services.auth_service import AuthService
import app.models  # <-- ensures all models are registered
from sqlalchemy import func

router = APIRouter()
auth_service = AuthService()

@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterIn, db: Session = Depends(get_db)):
    try:
        # Create new user using auth service
        user = await auth_service.create_user(db, payload)
        
        # Generate access token
        token = create_access_token(str(user.id))
        
        return TokenOut(
            access_token=token,
            token_type="bearer",
            user_id=user.id,
            username=user.username,
            email=user.email
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.post("/login", response_model=TokenOut)
async def login(payload: LoginIn, db: Session = Depends(get_db)):
    try:
        # Authenticate user
        user = await auth_service.authenticate_user(db, payload.email, payload.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Update last login
        await auth_service.update_user_last_login(db, user.id)
        
        # Generate access token
        token = create_access_token(str(user.id))
        
        return TokenOut(
            access_token=token,
            token_type="bearer",
            user_id=user.id,
            username=user.username,
            email=user.email
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.post("/logout")
async def logout(response: Response):
    """Logout endpoint - clears the token from client side"""
    try:
        # In a stateless JWT system, logout is handled client-side
        # But we can return a success message
        return {"message": "Successfully logged out"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout error: {str(e)}"
        )

@router.get("/me")
async def get_current_user_info(
    db: Session = Depends(get_db),
    authorization: str = Header(..., description="Authorization header with Bearer token")
):
    """Get current user information from token"""
    try:
        # Extract token from Authorization header
        if not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format"
            )
        
        token = authorization.split(" ")[1]
        user = await auth_service.get_current_user_from_token(db, token)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        return {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "created_at": user.created_at,
            "last_login": user.last_login
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
