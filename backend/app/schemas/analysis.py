"""Pydantic schemas for standalone analysis endpoints (speech, video, answer)."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AnswerAnalyzeRequest(BaseModel):
    question_text: str = Field(..., min_length=3)
    answer_text: str = Field(..., min_length=1)
    question_type: str = Field(default="technical")
    job_role: str = Field(default="Software Engineer")
    language: str = Field(default="en", pattern="^(en|ar)$")
    expected_concepts: Optional[str] = None


class AnswerAnalyzeResponse(BaseModel):
    score: float
    relevance: float
    clarity: float
    completeness: float
    technical_accuracy: float
    logical_structure: float
    example_usage: float
    communication_quality: float
    feedback: str
    strengths: List[str]
    improvements: List[str]
    rubric_breakdown: Dict[str, Any]
    evaluation_mode: str


class SpeechAnalyzeTextRequest(BaseModel):
    transcript: str = Field(..., min_length=1)
    duration_seconds: float = Field(default=30.0, gt=0)
    language: str = Field(default="en")
    pause_count: int = Field(default=0, ge=0)
    total_silence_seconds: float = Field(default=0.0, ge=0.0)


class SpeechAnalyzeResponse(BaseModel):
    transcript: str
    word_count: int
    duration_seconds: float
    speaking_rate_wpm: float
    pause_count: int
    total_silence_seconds: float
    filler_word_count: int
    filler_words: Dict[str, int]
    fluency_score: float
    detected_language: str
    transcription_engine: str
    interpretation_note: str


class VideoFrameAnalyzeRequest(BaseModel):
    frames_base64: List[str] = Field(..., min_length=1, max_length=30)
    camera_consent: bool = False


class VideoAnalyzeResponse(BaseModel):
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
