"""Pydantic schemas for User and UserProfile."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    headline: Optional[str] = None
    target_role: Optional[str] = None
    experience_level: str = "entry"
    university: Optional[str] = None
    bio: Optional[str] = None
    camera_consent: bool = False
    microphone_consent: bool = False
    data_retention_days: int = 30


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|ar)$")
    headline: Optional[str] = Field(default=None, max_length=255)
    target_role: Optional[str] = Field(default=None, max_length=120)
    experience_level: Optional[str] = Field(default=None, pattern="^(student|entry|mid|senior)$")
    university: Optional[str] = Field(default=None, max_length=255)
    bio: Optional[str] = Field(default=None, max_length=2000)
    camera_consent: Optional[bool] = None
    microphone_consent: Optional[bool] = None
    data_retention_days: Optional[int] = Field(default=None, ge=1, le=365)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    preferred_language: str
    created_at: datetime
    profile: Optional[UserProfileResponse] = None
