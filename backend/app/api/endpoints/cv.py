"""CV Upload, Parsing, and Role Skill-Matching endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.cv import UploadedCV
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.cv import (
    CVAnalysisResponse,
    CVListItemResponse,
    CVRoleCompareRequest,
    ExtractedSkillResponse,
)
from app.services.cv_service import CVService

router = APIRouter(prefix="/cv", tags=["CV Management"])


def _to_analysis_response(cv: UploadedCV) -> CVAnalysisResponse:
    return CVAnalysisResponse(
        id=cv.id,
        filename=cv.filename,
        file_size_bytes=cv.file_size_bytes,
        candidate_name=cv.candidate_name,
        email=cv.email,
        summary=cv.summary,
        education=cv.education_json or [],
        experience=cv.experience_json or [],
        projects=cv.projects_json or [],
        certifications=cv.certifications_json or [],
        keywords=cv.keywords_json or [],
        skills=[ExtractedSkillResponse.model_validate(s) for s in cv.extracted_skills],
        skill_match=cv.skill_match_json or {},
        analysis_mode=cv.analysis_mode,
        raw_text_preview=cv.raw_text[:600],
        created_at=cv.created_at,
    )


@router.post("/upload", response_model=CVAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def upload_cv(
    file: UploadFile = File(...),
    target_role_slug: Optional[str] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a PDF CV, extract structured data, and optionally match against a target role."""
    file_bytes = await file.read()
    service = CVService(db)
    cv = service.upload_and_analyze(
        user=current_user,
        filename=file.filename or "resume.pdf",
        file_bytes=file_bytes,
        target_role_slug=target_role_slug,
    )
    return _to_analysis_response(cv)


@router.get("/", response_model=List[CVListItemResponse])
def list_cvs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all CVs uploaded by the authenticated user."""
    service = CVService(db)
    cvs = service.list_user_cvs(current_user)
    return [
        CVListItemResponse(
            id=cv.id,
            filename=cv.filename,
            file_size_bytes=cv.file_size_bytes,
            candidate_name=cv.candidate_name,
            analysis_mode=cv.analysis_mode,
            is_active=cv.is_active,
            created_at=cv.created_at,
            skill_count=len(cv.extracted_skills),
        )
        for cv in cvs
    ]


@router.get("/{cv_id}/analysis", response_model=CVAnalysisResponse)
def get_cv_analysis(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve structured CV analysis for a specific uploaded CV."""
    service = CVService(db)
    cv = service.get_cv_for_user(cv_id, current_user)
    return _to_analysis_response(cv)


@router.post("/{cv_id}/compare", response_model=CVAnalysisResponse)
def compare_cv_with_role(
    cv_id: int,
    payload: CVRoleCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compare CV skills against a selected job role."""
    service = CVService(db)
    cv = service.compare_cv_to_role(cv_id, current_user, payload.job_role_slug)
    return _to_analysis_response(cv)


@router.delete("/{cv_id}", response_model=MessageResponse)
def delete_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an uploaded CV and its stored PDF file."""
    service = CVService(db)
    service.delete_cv(cv_id, current_user)
    return MessageResponse(message="CV deleted successfully.")
