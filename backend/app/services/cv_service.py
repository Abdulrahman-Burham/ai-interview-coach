"""CV upload, parsing, and job role skill-matching service."""

import hashlib
import os
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.ai.cv_analysis import (
    compare_skills_to_role,
    extract_text_from_pdf,
    parse_cv_text,
    validate_pdf_bytes,
)
from app.core.config import settings
from app.core.exceptions import BadRequestException, NotFoundException
from app.models.cv import UploadedCV
from app.models.user import User
from app.repositories.cv_repo import CVRepository
from app.repositories.interview_repo import InterviewRepository


class CVService:
    def __init__(self, db: Session):
        self.db = db
        self.cv_repo = CVRepository(db)
        self.interview_repo = InterviewRepository(db)

    def upload_and_analyze(
        self,
        user: User,
        filename: str,
        file_bytes: bytes,
        target_role_slug: Optional[str] = None,
    ) -> UploadedCV:
        if not filename.lower().endswith(".pdf"):
            raise BadRequestException("Only PDF files (.pdf) are supported for CV upload.")

        validate_pdf_bytes(file_bytes, max_size_mb=settings.MAX_UPLOAD_SIZE_MB)
        raw_text = extract_text_from_pdf(file_bytes)
        parsed = parse_cv_text(raw_text)

        # Save file securely with random UUID filename inside user-isolated directory
        content_hash = hashlib.sha256(file_bytes).hexdigest()
        user_dir = settings.upload_path / f"user_{user.id}"
        user_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}.pdf"
        stored_path = str(user_dir / safe_name)
        with open(stored_path, "wb") as f:
            f.write(file_bytes)

        skill_match: Dict[str, Any] = {}
        role_slug = target_role_slug or (user.profile.target_role if user.profile else None)
        if role_slug:
            role = self.interview_repo.get_job_role(slug=role_slug)
            if role:
                skill_names = [s["skill_name"] for s in parsed["skills"]]
                skill_match = compare_skills_to_role(
                    candidate_skills=skill_names,
                    required_skills=role.required_skills,
                    preferred_skills=role.preferred_skills,
                    cv_raw_text=raw_text,
                    role_description=role.description_en,
                )
                skill_match["job_role_slug"] = role.slug
                skill_match["job_role_title"] = role.title_en

        cv = UploadedCV(
            user_id=user.id,
            filename=os.path.basename(filename),
            stored_path=stored_path,
            file_size_bytes=len(file_bytes),
            content_hash=content_hash,
            raw_text=raw_text,
            candidate_name=parsed.get("candidate_name"),
            email=parsed.get("email"),
            summary=parsed.get("summary"),
            education_json=parsed.get("education", []),
            experience_json=parsed.get("experience", []),
            projects_json=parsed.get("projects", []),
            certifications_json=parsed.get("certifications", []),
            keywords_json=parsed.get("keywords", []),
            skill_match_json=skill_match,
            analysis_mode=parsed.get("analysis_mode", "local"),
            is_active=True,
        )
        return self.cv_repo.create_with_skills(cv, parsed.get("skills", []))

    def list_user_cvs(self, user: User) -> List[UploadedCV]:
        return self.cv_repo.list_by_user(user.id)

    def get_cv_for_user(self, cv_id: int, user: User) -> UploadedCV:
        cv = self.cv_repo.get_by_id_for_user(cv_id, user.id)
        if not cv:
            raise NotFoundException("CV")
        return cv

    def compare_cv_to_role(self, cv_id: int, user: User, job_role_slug: str) -> UploadedCV:
        cv = self.get_cv_for_user(cv_id, user)
        role = self.interview_repo.get_job_role(slug=job_role_slug)
        if not role:
            raise NotFoundException("JobRole")

        skill_names = [s.skill_name for s in cv.extracted_skills]
        skill_match = compare_skills_to_role(
            candidate_skills=skill_names,
            required_skills=role.required_skills,
            preferred_skills=role.preferred_skills,
            cv_raw_text=cv.raw_text,
            role_description=role.description_en,
        )
        skill_match["job_role_slug"] = role.slug
        skill_match["job_role_title"] = role.title_en
        cv.skill_match_json = skill_match
        self.db.commit()
        self.db.refresh(cv)
        return cv

    def delete_cv(self, cv_id: int, user: User) -> None:
        cv = self.get_cv_for_user(cv_id, user)
        if cv.stored_path and os.path.exists(cv.stored_path):
            try:
                os.remove(cv.stored_path)
            except OSError:
                pass
        self.cv_repo.delete(cv)
