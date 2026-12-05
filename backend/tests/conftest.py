"""Pytest configuration and shared fixtures for AI Interview Coach backend tests."""

import io
import os
import sys
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Ensure backend root is on sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import settings
from app.database.base import Base
from app.database.seed import seed_job_roles
from app.database.session import get_db
from app.main import app


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("db") / "test_ai_interview_coach.db"


@pytest.fixture(scope="function")
def db_session(test_db_path: Path, tmp_path: Path) -> Generator[Session, None, None]:
    settings.UPLOAD_DIR = str(tmp_path / "uploads")
    engine = create_engine(
        f"sqlite:///{test_db_path}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    seed_job_roles(db)
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def build_sample_cv_pdf(
    candidate_name: str = "Sara Al-Mansoor",
    email: str = "sara.mansoor@example.edu",
    extra_lines: list[str] | None = None,
) -> bytes:
    """Create a real text-based PDF CV in memory using ReportLab."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    lines = [
        candidate_name,
        f"Email: {email}",
        "Summary",
        "AI & Software Engineering senior student experienced in Python, FastAPI, PyTorch, and React.",
        "Education",
        "Bachelor of Science in Artificial Intelligence, Cairo University (2022 - 2026)",
        "Technical Skills",
        "Python, PyTorch, Scikit-learn, FastAPI, SQL, PostgreSQL, Docker, Git, React, TypeScript, OpenCV",
        "Experience",
        "Machine Learning Intern at TechLabs (2025 - Present)",
        "- Built NLP classification pipelines with Scikit-learn and Transformers improving F1 by 12%.",
        "- Deployed REST API services with FastAPI and Docker.",
        "Projects",
        "Smart Vision Attendance: Real-time face presence verification using OpenCV and MediaPipe.",
        "Certifications",
        "Deep Learning Specialization",
    ]
    if extra_lines:
        lines.extend(extra_lines)

    y = 750
    for line in lines:
        c.drawString(50, y, line)
        y -= 18
    c.save()
    return buffer.getvalue()


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Register and login a default test user and return Authorization headers."""
    client.post(
        "/api/auth/register",
        json={
            "email": "candidate@example.com",
            "full_name": "Candidate One",
            "password": "StrongPassword123!",
            "preferred_language": "en",
        },
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": "candidate@example.com", "password": "StrongPassword123!"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
