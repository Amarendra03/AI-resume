from pydantic import BaseModel, EmailStr

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class RegisterIn(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str  # MongoDB ObjectId as string
    username: str
    email: str
