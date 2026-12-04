from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., max_length=100)
    role: str
    status: str = "active"
    college_scope: Optional[str] = None


class UserCreate(UserBase):
    student_id: Optional[str] = Field(None, max_length=50)
    password: str = Field(..., min_length=12)
    is_college_president: bool = False
    is_university_president: bool = False
    temporary_password: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = None
    college_scope: Optional[str] = None
    is_college_president: Optional[bool] = None
    is_university_president: Optional[bool] = None
    temporary_password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    email: str
    student_id: Optional[str] = None
    role: str
    status: str
    college_scope: Optional[str] = None
    must_change_password: bool = False
    first_login: bool = False
    totp_enabled: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    requires_password_change: bool = False
    requires_totp: bool = False


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=12)


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(..., min_length=12)


class ActivationRequest(BaseModel):
    token: str
    password: str = Field(..., min_length=12)