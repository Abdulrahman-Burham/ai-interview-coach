"""Repository for UploadedCV and ExtractedSkill data access."""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.models.cv import ExtractedSkill, UploadedCV


class CVRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_by_user(self, user_id: int) -> List[UploadedCV]:
        return (
            self.db.query(UploadedCV)
            .options(joinedload(UploadedCV.extracted_skills))
            .filter(UploadedCV.user_id == user_id)
            .order_by(UploadedCV.created_at.desc())
            .all()
        )

    def get_by_id_for_user(self, cv_id: int, user_id: int) -> Optional[UploadedCV]:
        return (
            self.db.query(UploadedCV)
            .options(joinedload(UploadedCV.extracted_skills))
            .filter(UploadedCV.id == cv_id, UploadedCV.user_id == user_id)
            .first()
        )

    def get_latest_for_user(self, user_id: int) -> Optional[UploadedCV]:
        return (
            self.db.query(UploadedCV)
            .options(joinedload(UploadedCV.extracted_skills))
            .filter(UploadedCV.user_id == user_id, UploadedCV.is_active.is_(True))
            .order_by(UploadedCV.created_at.desc())
            .first()
        )

    def create_with_skills(self, cv: UploadedCV, skills: List[dict]) -> UploadedCV:
        self.db.add(cv)
        self.db.flush()
        for sk in skills:
            self.db.add(
                ExtractedSkill(
                    cv_id=cv.id,
                    skill_name=sk["skill_name"],
                    category=sk.get("category", "technical"),
                    proficiency_hint=sk.get("proficiency_hint"),
                    confidence=sk.get("confidence", 0.85),
                )
            )
        self.db.commit()
        self.db.refresh(cv)
        return cv

    def delete(self, cv: UploadedCV) -> None:
        self.db.delete(cv)
        self.db.commit()
