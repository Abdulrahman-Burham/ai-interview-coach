"""Pydantic schemas for CV upload and structured analysis."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ExtractedSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_name: str
    category: str
    proficiency_hint: Optional[str] = None
    confidence: float


class CVListItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_size_bytes: int
    candidate_name: Optional[str] = None
    analysis_mode: str
    is_active: bool
    created_at: datetime
    skill_count: int = 0


class CVAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_size_bytes: int
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    summary: Optional[str] = None
    education: List[Dict[str, Any]] = Field(default_factory=list)
    experience: List[Dict[str, Any]] = Field(default_factory=list)
    projects: List[Dict[str, Any]] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    skills: List[ExtractedSkillResponse] = Field(default_factory=list)
    skill_match: Dict[str, Any] = Field(default_factory=dict)
    analysis_mode: str
    raw_text_preview: str = ""
    created_at: datetime


class CVRoleCompareRequest(BaseModel):
    job_role_slug: str
