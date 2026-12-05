"""User profile, privacy consent, and data deletion endpoints."""

import os
import shutil
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.cv import UploadedCV
from app.models.interview import InterviewSession
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.user import UserProfileUpdate, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/users", tags=["User Profile & Privacy"])


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update profile fields, language preference, and privacy/consent flags."""
    service = AuthService(db)
    return service.update_profile(current_user, payload)


@router.delete("/data", response_model=MessageResponse)
def purge_user_interview_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete all CVs, interview sessions, and uploaded files owned by the user."""
    db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).delete()
    db.query(UploadedCV).filter(UploadedCV.user_id == current_user.id).delete()
    db.commit()

    user_dir = settings.upload_path / f"user_{current_user.id}"
    if user_dir.exists():
        shutil.rmtree(user_dir, ignore_errors=True)

    return MessageResponse(message="All uploaded CVs and interview history deleted successfully.")
