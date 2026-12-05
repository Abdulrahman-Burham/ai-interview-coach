"""Tests for interview session creation, start consent, answering, and completion."""

from fastapi.testclient import TestClient

from tests.conftest import build_sample_cv_pdf


def test_full_interview_workflow_en_and_ar(client: TestClient, auth_headers: dict[str, str]):
    # Upload CV first
    pdf_bytes = build_sample_cv_pdf()
    cv_resp = client.post(
        "/api/cv/upload",
        headers=auth_headers,
        files={"file": ("cv.pdf", pdf_bytes, "application/pdf")},
    )
    assert cv_resp.status_code == 201
    cv_id = cv_resp.json()["id"]

    # Create interview session
    create_resp = client.post(
        "/api/interviews/",
        headers=auth_headers,
        json={
            "job_role_slug": "ai-ml-engineer",
            "cv_id": cv_id,
            "language": "en",
            "difficulty": "medium",
            "interview_type": "mixed",
            "num_questions": 3,
            "camera_enabled": True,
            "microphone_enabled": True,
        },
    )
    assert create_resp.status_code == 201
    session = create_resp.json()
    session_id = session["id"]
    assert len(session["questions"]) == 3
    assert session["status"] == "created"

    # Start session
    start_resp = client.post(
        f"/api/interviews/{session_id}/start",
        headers=auth_headers,
        json={"camera_consent": True, "microphone_consent": True},
    )
    assert start_resp.status_code == 200
    assert start_resp.json()["status"] == "in_progress"

    # Submit answers with follow-up on Q1
    for idx, q in enumerate(session["questions"]):
        ans_resp = client.post(
            f"/api/interviews/{session_id}/answer",
            headers=auth_headers,
            json={
                "question_id": q["id"],
                "answer_text": (
                    "First, in my NLP project I used PyTorch and Scikit-learn to evaluate F1 scores "
                    "and latency trade-offs. For example, we reduced inference time by 35% through batching "
                    "and validated accuracy on a held-out test set."
                ),
                "input_mode": "voice",
                "duration_seconds": 35,
                "request_follow_up": idx == 0,
            },
        )
        assert ans_resp.status_code == 200
        ans_data = ans_resp.json()
        assert 0 <= ans_data["evaluation"]["score"] <= 100
        assert ans_data["speech_metric"] is not None
        if idx == 0:
            assert ans_data["follow_up_question"] is not None

    # Complete interview & generate report
    complete_resp = client.post(
        f"/api/interviews/{session_id}/complete",
        headers=auth_headers,
    )
    assert complete_resp.status_code == 200
    report = complete_resp.json()
    assert report["overall_score"] > 0
    assert "measured_metrics_summary" in report
    assert report["is_demo_mode"] is True

    # Test Arabic session creation
    ar_resp = client.post(
        "/api/interviews/",
        headers=auth_headers,
        json={
            "job_role_slug": "backend-developer",
            "language": "ar",
            "difficulty": "easy",
            "interview_type": "technical",
            "num_questions": 2,
        },
    )
    assert ar_resp.status_code == 201
    assert len(ar_resp.json()["questions"]) == 2
