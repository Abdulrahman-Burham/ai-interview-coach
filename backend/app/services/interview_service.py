"""Interview simulation lifecycle service."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.ai.answer_evaluation import evaluate_answer
from app.ai.computer_vision import CV_LIMITATIONS_NOTICE
from app.ai.question_generation import (
    generate_follow_up_question,
    generate_interview_questions,
)
from app.ai.speech_analysis import analyze_speech_metrics
from app.core.exceptions import BadRequestException, NotFoundException
from app.models.evaluation import (
    AnswerEvaluation,
    SpeechMetric,
    VisualMetric,
)
from app.models.interview import InterviewAnswer, InterviewQuestion, InterviewSession
from app.models.user import User
from app.repositories.cv_repo import CVRepository
from app.repositories.interview_repo import InterviewRepository
from app.schemas.interview import (
    AnswerSubmitRequest,
    InterviewCreateRequest,
    InterviewStartRequest,
)


class InterviewService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = InterviewRepository(db)
        self.cv_repo = CVRepository(db)

    def create_session(self, user: User, payload: InterviewCreateRequest) -> InterviewSession:
        role = self.repo.get_job_role(job_role_id=payload.job_role_id, slug=payload.job_role_slug)
        if not role:
            # Default to first role if none specified, or raise if invalid ID/slug given
            if payload.job_role_id is not None or payload.job_role_slug is not None:
                raise NotFoundException("JobRole")
            roles = self.repo.list_job_roles()
            if not roles:
                raise BadRequestException("No job roles are configured.")
            role = roles[0]

        cv_data: Optional[Dict[str, Any]] = None
        cv_id: Optional[int] = None
        if payload.cv_id is not None:
            cv = self.cv_repo.get_by_id_for_user(payload.cv_id, user.id)
            if not cv:
                raise NotFoundException("CV")
            cv_id = cv.id
            cv_data = {
                "skills": [{"skill_name": s.skill_name} for s in cv.extracted_skills],
                "projects": cv.projects_json,
                "experience": cv.experience_json,
            }
        else:
            latest_cv = self.cv_repo.get_latest_for_user(user.id)
            if latest_cv:
                cv_id = latest_cv.id
                cv_data = {
                    "skills": [{"skill_name": s.skill_name} for s in latest_cv.extracted_skills],
                    "projects": latest_cv.projects_json,
                    "experience": latest_cv.experience_json,
                }

        role_title = role.title_ar if payload.language == "ar" else role.title_en
        questions_data, ai_mode = generate_interview_questions(
            job_role_title=role_title,
            required_skills=role.required_skills,
            competencies=role.competencies,
            cv_data=cv_data,
            language=payload.language,
            difficulty=payload.difficulty,
            interview_type=payload.interview_type,
            num_questions=payload.num_questions,
        )

        title = payload.title or f"{role_title} ({payload.difficulty.title()} - {payload.interview_type.title()})"
        session = InterviewSession(
            user_id=user.id,
            cv_id=cv_id,
            job_role_id=role.id,
            title=title,
            job_role_name=role_title,
            language=payload.language,
            difficulty=payload.difficulty,
            interview_type=payload.interview_type,
            num_questions=len(questions_data),
            status="created",
            camera_enabled=payload.camera_enabled,
            microphone_enabled=payload.microphone_enabled,
            ai_mode=ai_mode,
        )
        self.db.add(session)
        self.db.flush()

        for q in questions_data:
            self.db.add(
                InterviewQuestion(
                    session_id=session.id,
                    order_index=q["order_index"],
                    question_text=q["question_text"],
                    question_type=q["question_type"],
                    difficulty=q["difficulty"],
                    topic=q.get("topic"),
                    expected_concepts=q.get("expected_concepts"),
                )
            )

        self.db.commit()
        return self.get_session(session.id, user)

    def list_sessions(self, user: User) -> List[InterviewSession]:
        return self.repo.list_sessions_for_user(user.id)

    def get_session(self, session_id: int, user: User) -> InterviewSession:
        session = self.repo.get_session_for_user(session_id, user.id)
        if not session:
            raise NotFoundException("InterviewSession")
        return session

    def start_session(
        self, session_id: int, user: User, payload: InterviewStartRequest
    ) -> InterviewSession:
        session = self.get_session(session_id, user)
        if session.status == "completed":
            raise BadRequestException("Cannot restart an already completed interview session.")

        # Enforce explicit consent for webcam/microphone usage
        session.camera_enabled = bool(payload.camera_consent)
        session.microphone_enabled = bool(payload.microphone_consent)
        if session.status == "created":
            session.status = "in_progress"
            session.started_at = datetime.now(timezone.utc)
        self.db.commit()
        return self.get_session(session.id, user)

    def submit_answer(
        self, session_id: int, user: User, payload: AnswerSubmitRequest
    ) -> Dict[str, Any]:
        session = self.get_session(session_id, user)
        if session.status == "completed":
            raise BadRequestException("Interview session is already completed.")

        if session.status == "created":
            session.status = "in_progress"
            session.started_at = datetime.now(timezone.utc)

        question = next((q for q in session.questions if q.id == payload.question_id), None)
        if not question:
            raise NotFoundException("InterviewQuestion")

        # Upsert answer if re-submitted for same question
        existing_answer = question.answer
        if existing_answer:
            self.db.delete(existing_answer)
            self.db.flush()

        answer = InterviewAnswer(
            session_id=session.id,
            question_id=question.id,
            answer_text=payload.answer_text.strip(),
            transcript_text=(payload.transcript_text or payload.answer_text).strip(),
            input_mode=payload.input_mode,
            duration_seconds=payload.duration_seconds,
        )
        self.db.add(answer)
        self.db.flush()

        eval_result = evaluate_answer(
            question_text=question.question_text,
            answer_text=payload.answer_text,
            question_type=question.question_type,
            job_role=session.job_role_name,
            language=session.language,
            expected_concepts=question.expected_concepts,
        )

        evaluation = AnswerEvaluation(
            answer_id=answer.id,
            score=eval_result["score"],
            relevance=eval_result["relevance"],
            clarity=eval_result["clarity"],
            completeness=eval_result["completeness"],
            technical_accuracy=eval_result["technical_accuracy"],
            logical_structure=eval_result["logical_structure"],
            example_usage=eval_result["example_usage"],
            communication_quality=eval_result["communication_quality"],
            feedback=eval_result["feedback"],
            strengths_json=eval_result["strengths"],
            improvements_json=eval_result["improvements"],
            rubric_breakdown_json=eval_result["rubric_breakdown"],
            evaluation_mode=eval_result["evaluation_mode"],
        )
        self.db.add(evaluation)

        speech_metric_obj: Optional[SpeechMetric] = None
        if payload.speech_metrics or payload.input_mode == "voice":
            sm_data = payload.speech_metrics or analyze_speech_metrics(
                transcript=answer.transcript_text or answer.answer_text,
                duration_seconds=max(1, payload.duration_seconds),
                language=session.language,
            )
            speech_metric_obj = SpeechMetric(
                answer_id=answer.id,
                word_count=int(sm_data.get("word_count", 0)),
                duration_seconds=float(sm_data.get("duration_seconds", payload.duration_seconds)),
                speaking_rate_wpm=float(sm_data.get("speaking_rate_wpm", 0.0)),
                pause_count=int(sm_data.get("pause_count", 0)),
                total_silence_seconds=float(sm_data.get("total_silence_seconds", 0.0)),
                filler_word_count=int(sm_data.get("filler_word_count", 0)),
                filler_words_json=sm_data.get("filler_words", {}),
                fluency_score=float(sm_data.get("fluency_score", 0.0)),
                detected_language=str(sm_data.get("detected_language", session.language)),
                transcription_engine=str(sm_data.get("transcription_engine", "browser-or-text")),
            )
            self.db.add(speech_metric_obj)

        visual_metric_obj: Optional[VisualMetric] = None
        if payload.visual_metrics and session.camera_enabled:
            vm = payload.visual_metrics
            visual_metric_obj = VisualMetric(
                answer_id=answer.id,
                frames_analyzed=int(vm.get("frames_analyzed", 0)),
                face_detected_ratio=float(vm.get("face_detected_ratio", 0.0)),
                avg_head_yaw_deg=float(vm.get("avg_head_yaw_deg", 0.0)),
                avg_head_pitch_deg=float(vm.get("avg_head_pitch_deg", 0.0)),
                head_movement_variance=float(vm.get("head_movement_variance", 0.0)),
                centered_gaze_ratio=float(vm.get("centered_gaze_ratio", 0.0)),
                visual_attention_score=float(vm.get("visual_attention_score", 0.0)),
                dominant_gaze_direction=str(vm.get("dominant_gaze_direction", "unknown")),
                limitations_notice=str(vm.get("limitations_notice", CV_LIMITATIONS_NOTICE)),
                cv_engine=str(vm.get("cv_engine", "mediapipe-facemesh")),
            )
            self.db.add(visual_metric_obj)

        follow_up_obj: Optional[InterviewQuestion] = None
        if payload.request_follow_up and not question.is_follow_up:
            fu_data, _ = generate_follow_up_question(
                original_question=question.question_text,
                candidate_answer=payload.answer_text,
                topic=question.topic,
                language=session.language,
                difficulty=session.difficulty,
            )
            max_order = max((q.order_index for q in session.questions), default=0)
            follow_up_obj = InterviewQuestion(
                session_id=session.id,
                order_index=max_order + 1,
                question_text=fu_data["question_text"],
                question_type="follow_up",
                difficulty=fu_data["difficulty"],
                topic=fu_data.get("topic"),
                expected_concepts=fu_data.get("expected_concepts"),
                is_follow_up=True,
                parent_question_id=question.id,
            )
            self.db.add(follow_up_obj)
            session.num_questions = len(session.questions) + 1

        self.db.commit()
        self.db.refresh(answer)
        self.db.refresh(evaluation)
        if speech_metric_obj:
            self.db.refresh(speech_metric_obj)
        if visual_metric_obj:
            self.db.refresh(visual_metric_obj)
        if follow_up_obj:
            self.db.refresh(follow_up_obj)

        return {
            "answer": answer,
            "evaluation": evaluation,
            "speech_metric": speech_metric_obj,
            "visual_metric": visual_metric_obj,
            "follow_up_question": follow_up_obj,
        }
