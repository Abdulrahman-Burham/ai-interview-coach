"""JobRole ORM model."""

from typing import List, Optional
from sqlalchemy import JSON, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class JobRole(Base, TimestampMixin):
    __tablename__ = "job_roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(150), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_ar: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    competencies: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    interview_sessions: Mapped[List["InterviewSession"]] = relationship(
        "InterviewSession", back_populates="job_role"
    )
