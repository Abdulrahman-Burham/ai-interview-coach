"""Tests for comprehensive Interview Reports and JSON/Markdown exports."""

from fastapi.testclient import TestClient


def test_report_retrieval_and_export(client: TestClient, auth_headers: dict[str, str]):
    # Create & complete a quick 2-question interview
    session_id = client.post(
        "/api/interviews/",
        headers=auth_headers,
        json={
            "job_role_slug": "full-stack-developer",
            "language": "en",
            "difficulty": "easy",
            "interview_type": "technical",
            "num_questions": 2,
        },
    ).json()["id"]

    session = client.get(f"/api/interviews/{session_id}", headers=auth_headers).json()
    for q in session["questions"]:
        client.post(
            f"/api/interviews/{session_id}/answer",
            headers=auth_headers,
            json={
                "question_id": q["id"],
                "answer_text": "I build REST APIs with FastAPI and React TypeScript with unit tests.",
                "input_mode": "text",
                "duration_seconds": 25,
            },
        )

    client.post(f"/api/interviews/{session_id}/complete", headers=auth_headers)

    report = client.get(f"/api/reports/{session_id}", headers=auth_headers)
    assert report.status_code == 200
    data = report.json()
    assert len(data["question_breakdown"]) == 2
    assert len(data["learning_resources"]) >= 1

    # Export JSON
    exp_json = client.get(f"/api/reports/{session_id}/export?format=json", headers=auth_headers)
    assert exp_json.status_code == 200
    assert "application/json" in exp_json.headers["content-type"]

    # Export Markdown
    exp_md = client.get(f"/api/reports/{session_id}/export?format=markdown", headers=auth_headers)
    assert exp_md.status_code == 200
    assert "# Interview Performance Report" in exp_md.text
