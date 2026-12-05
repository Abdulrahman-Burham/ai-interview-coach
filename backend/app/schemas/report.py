"""Pydantic schemas for comprehensive Interview Reports."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.schemas.interview import (
    AnswerEvaluationResponse,
    SpeechMetricResponse,
    VisualMetricResponse,
)


class QuestionReportItem(BaseModel):
    question_id: int
    order_index: int
    question_text: str
    question_type: str
    topic: Optional[str] = None
    answer_text: Optional[str] = None
    input_mode: Optional[str] = None
    duration_seconds: int = 0
    evaluation: Optional[AnswerEvaluationResponse] = None
    speech_metric: Optional[SpeechMetricResponse] = None
    visual_metric: Optional[VisualMetricResponse] = None


class SessionComparisonItem(BaseModel):
    session_id: int
    title: str
    job_role_name: str
    overall_score: float
    technical_score: float
    communication_score: float
    created_at: datetime


class InterviewReportResponse(BaseModel):
    session_id: int
    title: str
    job_role_name: str
    language: str
    difficulty: str
    interview_type: str
    overall_score: float
    technical_score: float
    relevance_score: float
    communication_score: float
    speech_score: float
    visual_score: float
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    learning_resources: List[Dict[str, str]] = Field(default_factory=list)
    measured_metrics_summary: Dict[str, Any] = Field(default_factory=dict)
    subjective_assessment_summary: str = ""
    is_demo_mode: bool = True
    question_breakdown: List[QuestionReportItem] = Field(default_factory=list)
    previous_sessions_comparison: List[SessionComparisonItem] = Field(default_factory=list)
    created_at: datetime
