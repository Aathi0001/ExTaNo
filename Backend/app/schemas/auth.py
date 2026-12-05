
from pydantic import BaseModel, Field, EmailStr


# Check username

class CheckUsernameRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)


class CheckUsernameResponse(BaseModel):
    username: str
    available: bool

# Registration

class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)


class RegisterResponse(BaseModel):
    message: str
    username: str


# Login

class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    message: str
    username: str
    full_name: str
    session_token: str
    expires_at: str

