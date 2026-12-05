"""InterviewSession, InterviewQuestion, and InterviewAnswer ORM models."""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class InterviewSession(Base, TimestampMixin):
    __tablename__ = "interview_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    cv_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("uploaded_cvs.id", ondelete="SET NULL"), nullable=True
    )
    job_role_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    job_role_name: Mapped[str] = mapped_column(String(150), nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(30), default="medium", nullable=False)
    interview_type: Mapped[str] = mapped_column(String(40), default="mixed", nullable=False)
    num_questions: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="created", nullable=False
    )  # created | in_progress | completed
    camera_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    microphone_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ai_mode: Mapped[str] = mapped_column(String(40), default="demo", nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="interview_sessions")
    cv: Mapped[Optional["UploadedCV"]] = relationship("UploadedCV", back_populates="interview_sessions")
    job_role: Mapped[Optional["JobRole"]] = relationship("JobRole", back_populates="interview_sessions")
    questions: Mapped[List["InterviewQuestion"]] = relationship(
        "InterviewQuestion",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="InterviewQuestion.order_index",
    )
    answers: Mapped[List["InterviewAnswer"]] = relationship(
        "InterviewAnswer", back_populates="session", cascade="all, delete-orphan"
    )
    report: Mapped[Optional["InterviewReport"]] = relationship(
        "InterviewReport", back_populates="session", uselist=False, cascade="all, delete-orphan"
    )


class InterviewQuestion(Base, TimestampMixin):
    __tablename__ = "interview_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(
        String(40), default="technical", nullable=False
    )  # technical | behavioral | situational | hr | follow_up
    difficulty: Mapped[str] = mapped_column(String(30), default="medium", nullable=False)
    topic: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    expected_concepts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_follow_up: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    parent_question_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    session: Mapped["InterviewSession"] = relationship("InterviewSession", back_populates="questions")
    answer: Mapped[Optional["InterviewAnswer"]] = relationship(
        "InterviewAnswer", back_populates="question", uselist=False, cascade="all, delete-orphan"
    )


class InterviewAnswer(Base, TimestampMixin):
    __tablename__ = "interview_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    question_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_questions.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    answer_text: Mapped[str] = mapped_column(Text, nullable=False)
    transcript_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    input_mode: Mapped[str] = mapped_column(String(20), default="text", nullable=False)  # text | voice
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    session: Mapped["InterviewSession"] = relationship("InterviewSession", back_populates="answers")
    question: Mapped["InterviewQuestion"] = relationship("InterviewQuestion", back_populates="answer")
    evaluation: Mapped[Optional["AnswerEvaluation"]] = relationship(
        "AnswerEvaluation", back_populates="answer", uselist=False, cascade="all, delete-orphan"
    )
    speech_metric: Mapped[Optional["SpeechMetric"]] = relationship(
        "SpeechMetric", back_populates="answer", uselist=False, cascade="all, delete-orphan"
    )
    visual_metric: Mapped[Optional["VisualMetric"]] = relationship(
        "VisualMetric", back_populates="answer", uselist=False, cascade="all, delete-orphan"
    )
