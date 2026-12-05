"""Pydantic schemas for JobRoles, InterviewSessions, Questions, and Answers."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class JobRoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title_en: str
    title_ar: str
    category: str
    description_en: str
    description_ar: str
    required_skills: List[str]
    preferred_skills: List[str]
    competencies: List[str]


class InterviewCreateRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    job_role_id: Optional[int] = None
    job_role_slug: Optional[str] = None
    cv_id: Optional[int] = None
    language: str = Field(default="en", pattern="^(en|ar)$")
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")
    interview_type: str = Field(
        default="mixed",
        pattern="^(technical|behavioral|situational|hr|mixed)$",
    )
    num_questions: int = Field(default=5, ge=1, le=12)
    camera_enabled: bool = False
    microphone_enabled: bool = False


class InterviewStartRequest(BaseModel):
    camera_consent: bool = False
    microphone_consent: bool = False


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_index: int
    question_text: str
    question_type: str
    difficulty: str
    topic: Optional[str] = None
    expected_concepts: Optional[str] = None
    is_follow_up: bool = False
    parent_question_id: Optional[int] = None
    answered: bool = False


class AnswerEvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    score: float
    relevance: float
    clarity: float
    completeness: float
    technical_accuracy: float
    logical_structure: float
    example_usage: float
    communication_quality: float
    feedback: str
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    rubric_breakdown: Dict[str, Any] = Field(default_factory=dict)
    evaluation_mode: str = "demo"


class SpeechMetricResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    word_count: int
    duration_seconds: float
    speaking_rate_wpm: float
    pause_count: int
    total_silence_seconds: float
    filler_word_count: int
    filler_words: Dict[str, int] = Field(default_factory=dict)
    fluency_score: float
    detected_language: str
    transcription_engine: str


class VisualMetricResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    frames_analyzed: int
    face_detected_ratio: float
    avg_head_yaw_deg: float
    avg_head_pitch_deg: float
    head_movement_variance: float
    centered_gaze_ratio: float
    visual_attention_score: float
    dominant_gaze_direction: str
    limitations_notice: str
    cv_engine: str


class AnswerSubmitRequest(BaseModel):
    question_id: int
    answer_text: str = Field(..., min_length=1, max_length=10000)
    transcript_text: Optional[str] = None
    input_mode: str = Field(default="text", pattern="^(text|voice)$")
    duration_seconds: int = Field(default=30, ge=0, le=1800)
    speech_metrics: Optional[Dict[str, Any]] = None
    visual_metrics: Optional[Dict[str, Any]] = None
    request_follow_up: bool = False


class AnswerSubmitResponse(BaseModel):
    answer_id: int
    question_id: int
    evaluation: AnswerEvaluationResponse
    speech_metric: Optional[SpeechMetricResponse] = None
    visual_metric: Optional[VisualMetricResponse] = None
    follow_up_question: Optional[QuestionResponse] = None


class InterviewSessionSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    job_role_name: str
    language: str
    difficulty: str
    interview_type: str
    num_questions: int
    status: str
    ai_mode: str
    overall_score: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class InterviewSessionDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    job_role_name: str
    cv_id: Optional[int] = None
    job_role_id: Optional[int] = None
    language: str
    difficulty: str
    interview_type: str
    num_questions: int
    status: str
    camera_enabled: bool
    microphone_enabled: bool
    ai_mode: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    questions: List[QuestionResponse] = Field(default_factory=list)
