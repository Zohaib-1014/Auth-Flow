from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum as PyEnum

class RoleEnum(str, PyEnum):
    user = "user"
    admin = "admin"

class ProfileRequest(BaseModel):
    email: EmailStr
    access_token: str

class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[RoleEnum] = None

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    is_active: bool
    is_verified: bool
    is_blocked: bool
    role: RoleEnum

    class Config:
        from_attributes = True

class EmailRequest(BaseModel):
    email: EmailStr

class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    old_password: str
    new_password: str
    access_token: str

class NewPasswordWithCode(BaseModel):
    email: EmailStr
    code: str
    new_password: str

class AdminEmailRequest(BaseModel):
    email: EmailStr
    access_token: str
