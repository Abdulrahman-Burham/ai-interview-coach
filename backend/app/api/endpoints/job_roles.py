"""Job Roles catalog endpoint."""

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.interview_repo import InterviewRepository
from app.schemas.interview import JobRoleResponse

router = APIRouter(prefix="/job-roles", tags=["Job Roles"])


@router.get("/", response_model=List[JobRoleResponse])
def list_job_roles(db: Session = Depends(get_db)):
    """List supported target job roles and their required/preferred skills."""
    repo = InterviewRepository(db)
    return repo.list_job_roles()
