"""AnswerEvaluation, SpeechMetric, VisualMetric, and InterviewReport ORM models."""

from typing import Any, Dict, List
from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class AnswerEvaluation(Base, TimestampMixin):
    __tablename__ = "answer_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    answer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_answers.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    score: Mapped[float] = mapped_column(Float, nullable=False)
    relevance: Mapped[float] = mapped_column(Float, nullable=False)
    clarity: Mapped[float] = mapped_column(Float, nullable=False)
    completeness: Mapped[float] = mapped_column(Float, nullable=False)
    technical_accuracy: Mapped[float] = mapped_column(Float, nullable=False)
    logical_structure: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    example_usage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    communication_quality: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    strengths_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    improvements_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    rubric_breakdown_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    evaluation_mode: Mapped[str] = mapped_column(String(40), default="demo", nullable=False)

    answer: Mapped["InterviewAnswer"] = relationship("InterviewAnswer", back_populates="evaluation")


class SpeechMetric(Base, TimestampMixin):
    __tablename__ = "speech_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    answer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_answers.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    speaking_rate_wpm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    pause_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_silence_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    filler_word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    filler_words_json: Mapped[Dict[str, int]] = mapped_column(JSON, default=dict, nullable=False)
    fluency_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    detected_language: Mapped[str] = mapped_column(String(20), default="en", nullable=False)
    transcription_engine: Mapped[str] = mapped_column(String(50), default="text", nullable=False)

    answer: Mapped["InterviewAnswer"] = relationship("InterviewAnswer", back_populates="speech_metric")


class VisualMetric(Base, TimestampMixin):
    __tablename__ = "visual_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    answer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_answers.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    frames_analyzed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    face_detected_ratio: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    avg_head_yaw_deg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    avg_head_pitch_deg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    head_movement_variance: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    centered_gaze_ratio: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    visual_attention_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    dominant_gaze_direction: Mapped[str] = mapped_column(String(40), default="unknown", nullable=False)
    limitations_notice: Mapped[str] = mapped_column(Text, default="", nullable=False)
    cv_engine: Mapped[str] = mapped_column(String(50), default="mediapipe", nullable=False)

    answer: Mapped["InterviewAnswer"] = relationship("InterviewAnswer", back_populates="visual_metric")


class InterviewReport(Base, TimestampMixin):
    __tablename__ = "interview_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    technical_score: Mapped[float] = mapped_column(Float, nullable=False)
    relevance_score: Mapped[float] = mapped_column(Float, nullable=False)
    communication_score: Mapped[float] = mapped_column(Float, nullable=False)
    speech_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    visual_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    strengths_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    weaknesses_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    recommendations_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    learning_resources_json: Mapped[List[Dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    measured_metrics_summary_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    subjective_assessment_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_demo_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    session: Mapped["InterviewSession"] = relationship("InterviewSession", back_populates="report")
