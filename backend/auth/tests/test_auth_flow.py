# File: auth/tests/test_auth_flow.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..database import Base, get_db
from ..routes_user import router as user_router
from ..routes_admin import router as admin_router
from fastapi import FastAPI

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_auth.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Create test app
app = FastAPI()
app.include_router(user_router)
app.include_router(admin_router)
app.dependency_overrides[get_db] = override_get_db

# Create tables
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_user_signup_flow():
    """Test complete user signup and login flow"""
    # Test user signup
    signup_data = {
        "email": "test@example.com",
        "password": "TestPass123",
        "full_name": "Test User"
    }
    
    response = client.post("/api/v1/auth/user/signup", json=signup_data)
    assert response.status_code == 200
    assert "registered successfully" in response.json()["message"]
    
    # Test login without verification (should fail)
    login_data = {
        "email": "test@example.com",
        "password": "TestPass123"
    }
    
    response = client.post("/api/v1/auth/user/login", json=login_data)
    assert response.status_code == 401
    assert "Email not verified" in response.json()["detail"]

def test_admin_signup_flow():
    """Test complete admin signup and login flow"""
    # Test admin signup with correct invite code
    signup_data = {
        "email": "admin@example.com",
        "password": "AdminPass123",
        "full_name": "Test Admin",
        "admin_invite_code": "ADMIN2024"
    }
    
    response = client.post("/api/v1/auth/admin/signup", json=signup_data)
    assert response.status_code == 200
    assert "registered successfully" in response.json()["message"]
    
    # Test admin signup with wrong invite code (should fail)
    signup_data_wrong = {
        "email": "admin2@example.com",
        "password": "AdminPass123",
        "full_name": "Test Admin 2",
        "admin_invite_code": "WRONG_CODE"
    }
    
    response = client.post("/api/v1/auth/admin/signup", json=signup_data_wrong)
    assert response.status_code == 422  # Validation error

def test_password_validation():
    """Test password validation"""
    # Test weak password
    signup_data = {
        "email": "weak@example.com",
        "password": "123",  # Too short
        "full_name": "Weak User"
    }
    
    response = client.post("/api/v1/auth/user/signup", json=signup_data)
    assert response.status_code == 422  # Validation error

def test_duplicate_email():
    """Test duplicate email registration"""
    signup_data = {
        "email": "duplicate@example.com",
        "password": "TestPass123",
        "full_name": "Duplicate User"
    }
    
    # First registration should succeed
    response = client.post("/api/v1/auth/user/signup", json=signup_data)
    assert response.status_code == 200
    
    # Second registration with same email should fail
    response = client.post("/api/v1/auth/user/signup", json=signup_data)
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

if __name__ == "__main__":
    pytest.main([__file__])
