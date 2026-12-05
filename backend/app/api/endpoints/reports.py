"""Interview Reports retrieval and export endpoints."""

import json
from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.report import InterviewReportResponse
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Interview Reports"])


@router.get("/{interview_id}", response_model=InterviewReportResponse)
def get_interview_report(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get comprehensive interview performance report and historical session comparison."""
    service = ReportService(db)
    return service.get_report_payload(interview_id, current_user)


@router.get("/{interview_id}/export")
def export_interview_report(
    interview_id: int,
    format: str = Query(default="json", pattern="^(json|markdown)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Export interview performance report as downloadable JSON or Markdown."""
    service = ReportService(db)
    payload = service.get_report_payload(interview_id, current_user)

    if format == "markdown":
        lines = [
            f"# Interview Performance Report: {payload['title']}",
            f"- **Role:** {payload['job_role_name']}",
            f"- **Difficulty:** {payload['difficulty']} | **Language:** {payload['language']}",
            f"- **Overall Score:** {payload['overall_score']}/100",
            f"- **Technical:** {payload['technical_score']}/100 | **Relevance:** {payload['relevance_score']}/100 | **Communication:** {payload['communication_score']}/100",
            "",
            "## Subjective Assessment Summary",
            payload["subjective_assessment_summary"],
            "",
            "## Strengths",
            *[f"- {s}" for s in payload["strengths"]],
            "",
            "## Areas for Improvement",
            *[f"- {w}" for w in payload["weaknesses"]],
            "",
            "## Recommendations",
            *[f"- {r}" for r in payload["recommendations"]],
        ]
        md_content = "\n".join(lines)
        return Response(
            content=md_content,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="interview_report_{interview_id}.md"'},
        )

    return Response(
        content=json.dumps(payload, indent=2, default=str, ensure_ascii=False),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="interview_report_{interview_id}.json"'},
    )
