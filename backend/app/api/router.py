"""Aggregate API v1 router."""

from fastapi import APIRouter

from app.api.endpoints import (
    analysis,
    auth,
    cv,
    interviews,
    job_roles,
    reports,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(cv.router)
api_router.include_router(job_roles.router)
api_router.include_router(interviews.router)
api_router.include_router(analysis.router)
api_router.include_router(reports.router)
