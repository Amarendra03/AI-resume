# FastAPI Authentication Module

A complete, secure authentication system with strict separation between user and admin functionality.

## Features

- ✅ User signup with email verification
- ✅ User login with JWT tokens
- ✅ Admin signup (requires invite code)
- ✅ Admin login with JWT tokens
- ✅ Refresh token system
- ✅ Email verification flow
- ✅ Password strength validation
- ✅ Secure password hashing (bcrypt)
- ✅ Strict separation of user/admin code

## Installation

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file:

```env
# Database
DATABASE_URL=sqlite:///./auth.db

# Security
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=14

# Admin
ADMIN_INVITE_CODE=ADMIN2024

# Email (optional - will use console fallback if not configured)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_TLS=true
FROM_EMAIL=noreply@example.com

# Frontend
FRONTEND_URL=http://localhost:3000
```

## Usage

### 1. Basic Integration

```python
from fastapi import FastAPI
from auth import router_user, router_admin, create_tables

app = FastAPI()
app.include_router(router_user)
app.include_router(router_admin)

# Create database tables
create_tables()
```

### 2. User Endpoints

#### Signup
```bash
POST /api/v1/auth/user/signup
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "full_name": "John Doe"
}
```

#### Verify Email
```bash
GET /api/v1/auth/user/verify-email?token=VERIFICATION_TOKEN
```

#### Login
```bash
POST /api/v1/auth/user/login
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

#### Refresh Token
```bash
POST /api/v1/auth/user/refresh
{
  "refresh_token": "REFRESH_TOKEN"
}
```

#### Logout
```bash
POST /api/v1/auth/user/logout
{
  "refresh_token": "REFRESH_TOKEN"
}
```

### 3. Admin Endpoints

#### Signup (requires invite code)
```bash
POST /api/v1/auth/admin/signup
{
  "email": "admin@example.com",
  "password": "AdminPass123",
  "full_name": "Admin User",
  "admin_invite_code": "ADMIN2024"
}
```

#### Login
```bash
POST /api/v1/auth/admin/login
{
  "email": "admin@example.com",
  "password": "AdminPass123"
}
```

## Security Features

- **Password Requirements**: Minimum 8 characters, uppercase, lowercase, digit
- **JWT Tokens**: Access tokens (15 min), Refresh tokens (14 days)
- **Email Verification**: Required before login
- **Admin Invite Code**: Required for admin signup
- **Token Revocation**: Logout revokes refresh tokens
- **Secure Hashing**: bcrypt for passwords

## File Structure

```
auth/
├── config.py              # Environment configuration
├── database.py            # Database setup
├── models_user.py         # User model
├── models_admin.py        # Admin model
├── models_common.py       # Shared models (tokens)
├── schemas_user.py        # User Pydantic schemas
├── schemas_admin.py       # Admin Pydantic schemas
├── security.py            # JWT and password utilities
├── emailer.py             # Email service
├── crud_user.py           # User database operations
├── crud_admin.py          # Admin database operations
├── deps.py                # FastAPI dependencies
├── routes_user.py         # User endpoints only
├── routes_admin.py        # Admin endpoints only
├── __init__.py            # Module exports
├── requirements.txt       # Dependencies
├── tests/                 # Test files
└── README.md              # This file
```

## Testing

```bash
python -m pytest auth/tests/
```

## Email Configuration

The system supports both SMTP and console fallback:

- **SMTP**: Configure SMTP settings in `.env` for real email sending
- **Console Fallback**: If SMTP not configured, emails are printed to console

## Dependencies

- FastAPI
- SQLAlchemy
- Pydantic
- python-jose (JWT)
- passlib (password hashing)
- email-validator
- python-dotenv

