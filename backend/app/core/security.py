from datetime import datetime, timedelta
from typing import Optional, Union
from uuid import uuid4

from jose import jwt, JWTError, ExpiredSignatureError
from passlib.context import CryptContext
from app.core.config import settings

# Algorithm for JWT
ALGORITHM = "HS256"

# Password hashing context (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against its hashed password."""
    return pwd_context.verify(password, hashed_password)


def create_access_token(
    subject: Union[str, int], expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    :param subject: User identifier (email/ID)
    :param expires_delta: Custom expiration (default: settings.JWT_EXPIRE_MINUTES)
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)

    expire = datetime.utcnow() + expires_delta
    payload = {
        "sub": str(subject),          # Subject (user identifier)
        "exp": expire,                # Expiration time
        "iat": datetime.utcnow(),     # Issued at
        "jti": str(uuid4()),          # Unique token ID
        "iss": "greensort-backend",   # Issuer (optional, for validation)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT token.
    Returns the decoded payload if valid, else None.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        # Token expired
        return None
    except JWTError:
        # Invalid token
        return None


def get_current_user(token: str) -> Optional[str]:
    """
    Extract the user (subject) from a token if valid.
    Returns the user ID/email or None.
    """
    payload = decode_token(token)
    if payload:
        return payload.get("sub")
    return None
