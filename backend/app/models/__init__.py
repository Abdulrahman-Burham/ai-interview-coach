"""Export all ORM models so SQLAlchemy metadata discovers them."""

from app.models.user import User, UserProfile
from app.models.cv import UploadedCV, ExtractedSkill
from app.models.job_role import JobRole
from app.models.interview import InterviewSession, InterviewQuestion, InterviewAnswer
from app.models.evaluation import (
    AnswerEvaluation,
    SpeechMetric,
    VisualMetric,
    InterviewReport,
)

__all__ = [
    "User",
    "UserProfile",
    "UploadedCV",
    "ExtractedSkill",
    "JobRole",
    "InterviewSession",
    "InterviewQuestion",
    "InterviewAnswer",
    "AnswerEvaluation",
    "SpeechMetric",
    "VisualMetric",
    "InterviewReport",
]
