"""Repository for InterviewSession, Questions, Answers, and Reports."""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.models.interview import InterviewAnswer, InterviewQuestion, InterviewSession
from app.models.job_role import JobRole


class InterviewRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_job_roles(self) -> List[JobRole]:
        return self.db.query(JobRole).order_by(JobRole.id.asc()).all()

    def get_job_role(
        self, job_role_id: Optional[int] = None, slug: Optional[str] = None
    ) -> Optional[JobRole]:
        if job_role_id is not None:
            return self.db.query(JobRole).filter(JobRole.id == job_role_id).first()
        if slug:
            return self.db.query(JobRole).filter(JobRole.slug == slug).first()
        return None

    def list_sessions_for_user(self, user_id: int) -> List[InterviewSession]:
        return (
            self.db.query(InterviewSession)
            .options(joinedload(InterviewSession.report))
            .filter(InterviewSession.user_id == user_id)
            .order_by(InterviewSession.created_at.desc())
            .all()
        )

    def get_session_for_user(
        self, session_id: int, user_id: int
    ) -> Optional[InterviewSession]:
        return (
            self.db.query(InterviewSession)
            .options(
                joinedload(InterviewSession.questions).joinedload(InterviewQuestion.answer).joinedload(InterviewAnswer.evaluation),
                joinedload(InterviewSession.questions).joinedload(InterviewQuestion.answer).joinedload(InterviewAnswer.speech_metric),
                joinedload(InterviewSession.questions).joinedload(InterviewQuestion.answer).joinedload(InterviewAnswer.visual_metric),
                joinedload(InterviewSession.report),
            )
            .filter(InterviewSession.id == session_id, InterviewSession.user_id == user_id)
            .first()
        )
