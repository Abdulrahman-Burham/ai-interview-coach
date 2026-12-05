"""Interview simulation REST API endpoints."""

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.interview import InterviewSession
from app.models.user import User
from app.schemas.interview import (
    AnswerEvaluationResponse,
    AnswerSubmitRequest,
    AnswerSubmitResponse,
    InterviewCreateRequest,
    InterviewSessionDetailResponse,
    InterviewSessionSummaryResponse,
    InterviewStartRequest,
    QuestionResponse,
    SpeechMetricResponse,
    VisualMetricResponse,
)
from app.schemas.report import InterviewReportResponse
from app.services.interview_service import InterviewService
from app.services.report_service import ReportService

router = APIRouter(prefix="/interviews", tags=["Interviews"])


def _to_question_response(q) -> QuestionResponse:
    return QuestionResponse(
        id=q.id,
        order_index=q.order_index,
        question_text=q.question_text,
        question_type=q.question_type,
        difficulty=q.difficulty,
        topic=q.topic,
        expected_concepts=q.expected_concepts,
        is_follow_up=q.is_follow_up,
        parent_question_id=q.parent_question_id,
        answered=q.answer is not None,
    )


def _to_session_detail(s: InterviewSession) -> InterviewSessionDetailResponse:
    return InterviewSessionDetailResponse(
        id=s.id,
        title=s.title,
        job_role_name=s.job_role_name,
        cv_id=s.cv_id,
        job_role_id=s.job_role_id,
        language=s.language,
        difficulty=s.difficulty,
        interview_type=s.interview_type,
        num_questions=s.num_questions,
        status=s.status,
        camera_enabled=s.camera_enabled,
        microphone_enabled=s.microphone_enabled,
        ai_mode=s.ai_mode,
        started_at=s.started_at,
        completed_at=s.completed_at,
        created_at=s.created_at,
        questions=[_to_question_response(q) for q in sorted(s.questions, key=lambda x: x.order_index)],
    )


@router.post("/", response_model=InterviewSessionDetailResponse, status_code=status.HTTP_201_CREATED)
def create_interview(
    payload: InterviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a personalized interview session based on uploaded CV and target role."""
    service = InterviewService(db)
    session = service.create_session(current_user, payload)
    return _to_session_detail(session)


@router.get("/", response_model=List[InterviewSessionSummaryResponse])
def list_interviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all interview sessions belonging to the authenticated user."""
    service = InterviewService(db)
    sessions = service.list_sessions(current_user)
    return [
        InterviewSessionSummaryResponse(
            id=s.id,
            title=s.title,
            job_role_name=s.job_role_name,
            language=s.language,
            difficulty=s.difficulty,
            interview_type=s.interview_type,
            num_questions=s.num_questions,
            status=s.status,
            ai_mode=s.ai_mode,
            overall_score=s.report.overall_score if s.report else None,
            created_at=s.created_at,
            completed_at=s.completed_at,
        )
        for s in sessions
    ]


@router.get("/{interview_id}", response_model=InterviewSessionDetailResponse)
def get_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get detailed information and generated questions for an interview session."""
    service = InterviewService(db)
    session = service.get_session(interview_id, current_user)
    return _to_session_detail(session)


@router.post("/{interview_id}/start", response_model=InterviewSessionDetailResponse)
def start_interview(
    interview_id: int,
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start an interview session after recording explicit camera/microphone consent."""
    service = InterviewService(db)
    session = service.start_session(interview_id, current_user, payload)
    return _to_session_detail(session)


@router.post("/{interview_id}/answer", response_model=AnswerSubmitResponse)
def submit_answer(
    interview_id: int,
    payload: AnswerSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit an answer for a question, evaluate it via AI/NLP, and optionally generate a follow-up."""
    service = InterviewService(db)
    res = service.submit_answer(interview_id, current_user, payload)
    ev = res["evaluation"]
    sm = res["speech_metric"]
    vm = res["visual_metric"]
    fu = res["follow_up_question"]

    return AnswerSubmitResponse(
        answer_id=res["answer"].id,
        question_id=payload.question_id,
        evaluation=AnswerEvaluationResponse(
            score=ev.score,
            relevance=ev.relevance,
            clarity=ev.clarity,
            completeness=ev.completeness,
            technical_accuracy=ev.technical_accuracy,
            logical_structure=ev.logical_structure,
            example_usage=ev.example_usage,
            communication_quality=ev.communication_quality,
            feedback=ev.feedback,
            strengths=ev.strengths_json,
            improvements=ev.improvements_json,
            rubric_breakdown=ev.rubric_breakdown_json,
            evaluation_mode=ev.evaluation_mode,
        ),
        speech_metric=SpeechMetricResponse(
            word_count=sm.word_count,
            duration_seconds=sm.duration_seconds,
            speaking_rate_wpm=sm.speaking_rate_wpm,
            pause_count=sm.pause_count,
            total_silence_seconds=sm.total_silence_seconds,
            filler_word_count=sm.filler_word_count,
            filler_words=sm.filler_words_json,
            fluency_score=sm.fluency_score,
            detected_language=sm.detected_language,
            transcription_engine=sm.transcription_engine,
        ) if sm else None,
        visual_metric=VisualMetricResponse(
            frames_analyzed=vm.frames_analyzed,
            face_detected_ratio=vm.face_detected_ratio,
            avg_head_yaw_deg=vm.avg_head_yaw_deg,
            avg_head_pitch_deg=vm.avg_head_pitch_deg,
            head_movement_variance=vm.head_movement_variance,
            centered_gaze_ratio=vm.centered_gaze_ratio,
            visual_attention_score=vm.visual_attention_score,
            dominant_gaze_direction=vm.dominant_gaze_direction,
            limitations_notice=vm.limitations_notice,
            cv_engine=vm.cv_engine,
        ) if vm else None,
        follow_up_question=_to_question_response(fu) if fu else None,
    )


@router.post("/{interview_id}/complete", response_model=InterviewReportResponse)
def complete_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Complete the interview session and compile the comprehensive performance report."""
    report_service = ReportService(db)
    report_service.complete_and_generate_report(interview_id, current_user)
    return report_service.get_report_payload(interview_id, current_user)
