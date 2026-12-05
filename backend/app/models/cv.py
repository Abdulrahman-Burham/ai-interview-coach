"""UploadedCV and ExtractedSkill ORM models."""

from typing import Any, Dict, List, Optional
from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class UploadedCV(Base, TimestampMixin):
    __tablename__ = "uploaded_cvs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    candidate_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    education_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    experience_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    projects_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    certifications_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    keywords_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    skill_match_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    analysis_mode: Mapped[str] = mapped_column(String(50), default="local", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="cvs")
    extracted_skills: Mapped[List["ExtractedSkill"]] = relationship(
        "ExtractedSkill", back_populates="cv", cascade="all, delete-orphan"
    )
    interview_sessions: Mapped[List["InterviewSession"]] = relationship(
        "InterviewSession", back_populates="cv"
    )


class ExtractedSkill(Base, TimestampMixin):
    __tablename__ = "extracted_skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cv_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("uploaded_cvs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="technical", nullable=False)
    proficiency_hint: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)

    cv: Mapped["UploadedCV"] = relationship("UploadedCV", back_populates="extracted_skills")
