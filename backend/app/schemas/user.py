from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=100, examples=["alice"])
    email: EmailStr = Field(..., examples=["alice@example.com"])


class UserRegister(UserBase):
    password: str = Field(..., min_length=6, max_length=128, examples=["secretpassword123"])


class UserLogin(BaseModel):
    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(..., examples=["secretpassword123"])


class UserResponse(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
