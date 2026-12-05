"""Initial schema for AI Interview Coach.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-05
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("preferred_language", sa.String(length=10), nullable=False, server_default="en"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "user_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("headline", sa.String(length=255), nullable=True),
        sa.Column("target_role", sa.String(length=120), nullable=True),
        sa.Column("experience_level", sa.String(length=50), nullable=False, server_default="entry"),
        sa.Column("university", sa.String(length=255), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("camera_consent", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("microphone_consent", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("data_retention_days", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "job_roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=100), nullable=False, unique=True),
        sa.Column("title_en", sa.String(length=150), nullable=False),
        sa.Column("title_ar", sa.String(length=150), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_ar", sa.Text(), nullable=False),
        sa.Column("required_skills", sa.JSON(), nullable=False),
        sa.Column("preferred_skills", sa.JSON(), nullable=False),
        sa.Column("competencies", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_job_roles_slug", "job_roles", ["slug"], unique=True)

    op.create_table(
        "uploaded_cvs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=512), nullable=True),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("candidate_name", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("education_json", sa.JSON(), nullable=False),
        sa.Column("experience_json", sa.JSON(), nullable=False),
        sa.Column("projects_json", sa.JSON(), nullable=False),
        sa.Column("certifications_json", sa.JSON(), nullable=False),
        sa.Column("keywords_json", sa.JSON(), nullable=False),
        sa.Column("skill_match_json", sa.JSON(), nullable=False),
        sa.Column("analysis_mode", sa.String(length=50), nullable=False, server_default="local"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "extracted_skills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cv_id", sa.Integer(), sa.ForeignKey("uploaded_cvs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False, server_default="technical"),
        sa.Column("proficiency_hint", sa.String(length=60), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.85"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "interview_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("cv_id", sa.Integer(), sa.ForeignKey("uploaded_cvs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("job_role_id", sa.Integer(), sa.ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("job_role_name", sa.String(length=150), nullable=False),
        sa.Column("language", sa.String(length=10), nullable=False, server_default="en"),
        sa.Column("difficulty", sa.String(length=30), nullable=False, server_default="medium"),
        sa.Column("interview_type", sa.String(length=40), nullable=False, server_default="mixed"),
        sa.Column("num_questions", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="created"),
        sa.Column("camera_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("microphone_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("ai_mode", sa.String(length=40), nullable=False, server_default="demo"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "interview_questions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), sa.ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("question_type", sa.String(length=40), nullable=False, server_default="technical"),
        sa.Column("difficulty", sa.String(length=30), nullable=False, server_default="medium"),
        sa.Column("topic", sa.String(length=120), nullable=True),
        sa.Column("expected_concepts", sa.Text(), nullable=True),
        sa.Column("is_follow_up", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("parent_question_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "interview_answers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), sa.ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("question_id", sa.Integer(), sa.ForeignKey("interview_questions.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("answer_text", sa.Text(), nullable=False),
        sa.Column("transcript_text", sa.Text(), nullable=True),
        sa.Column("input_mode", sa.String(length=20), nullable=False, server_default="text"),
        sa.Column("duration_seconds", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "answer_evaluations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("answer_id", sa.Integer(), sa.ForeignKey("interview_answers.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("relevance", sa.Float(), nullable=False),
        sa.Column("clarity", sa.Float(), nullable=False),
        sa.Column("completeness", sa.Float(), nullable=False),
        sa.Column("technical_accuracy", sa.Float(), nullable=False),
        sa.Column("logical_structure", sa.Float(), nullable=False, server_default="0"),
        sa.Column("example_usage", sa.Float(), nullable=False, server_default="0"),
        sa.Column("communication_quality", sa.Float(), nullable=False, server_default="0"),
        sa.Column("feedback", sa.Text(), nullable=False),
        sa.Column("strengths_json", sa.JSON(), nullable=False),
        sa.Column("improvements_json", sa.JSON(), nullable=False),
        sa.Column("rubric_breakdown_json", sa.JSON(), nullable=False),
        sa.Column("evaluation_mode", sa.String(length=40), nullable=False, server_default="demo"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "speech_metrics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("answer_id", sa.Integer(), sa.ForeignKey("interview_answers.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("word_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duration_seconds", sa.Float(), nullable=False, server_default="0"),
        sa.Column("speaking_rate_wpm", sa.Float(), nullable=False, server_default="0"),
        sa.Column("pause_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_silence_seconds", sa.Float(), nullable=False, server_default="0"),
        sa.Column("filler_word_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("filler_words_json", sa.JSON(), nullable=False),
        sa.Column("fluency_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("detected_language", sa.String(length=20), nullable=False, server_default="en"),
        sa.Column("transcription_engine", sa.String(length=50), nullable=False, server_default="text"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "visual_metrics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("answer_id", sa.Integer(), sa.ForeignKey("interview_answers.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("frames_analyzed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("face_detected_ratio", sa.Float(), nullable=False, server_default="0"),
        sa.Column("avg_head_yaw_deg", sa.Float(), nullable=False, server_default="0"),
        sa.Column("avg_head_pitch_deg", sa.Float(), nullable=False, server_default="0"),
        sa.Column("head_movement_variance", sa.Float(), nullable=False, server_default="0"),
        sa.Column("centered_gaze_ratio", sa.Float(), nullable=False, server_default="0"),
        sa.Column("visual_attention_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("dominant_gaze_direction", sa.String(length=40), nullable=False, server_default="unknown"),
        sa.Column("limitations_notice", sa.Text(), nullable=False, server_default=""),
        sa.Column("cv_engine", sa.String(length=50), nullable=False, server_default="mediapipe"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "interview_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), sa.ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("overall_score", sa.Float(), nullable=False),
        sa.Column("technical_score", sa.Float(), nullable=False),
        sa.Column("relevance_score", sa.Float(), nullable=False),
        sa.Column("communication_score", sa.Float(), nullable=False),
        sa.Column("speech_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("visual_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("strengths_json", sa.JSON(), nullable=False),
        sa.Column("weaknesses_json", sa.JSON(), nullable=False),
        sa.Column("recommendations_json", sa.JSON(), nullable=False),
        sa.Column("learning_resources_json", sa.JSON(), nullable=False),
        sa.Column("measured_metrics_summary_json", sa.JSON(), nullable=False),
        sa.Column("subjective_assessment_summary", sa.Text(), nullable=False, server_default=""),
        sa.Column("is_demo_mode", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("interview_reports")
    op.drop_table("visual_metrics")
    op.drop_table("speech_metrics")
    op.drop_table("answer_evaluations")
    op.drop_table("interview_answers")
    op.drop_table("interview_questions")
    op.drop_table("interview_sessions")
    op.drop_table("extracted_skills")
    op.drop_table("uploaded_cvs")
    op.drop_table("job_roles")
    op.drop_table("user_profiles")
    op.drop_table("users")
