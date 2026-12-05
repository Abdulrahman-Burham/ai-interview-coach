"""Tests for CV upload validation, PDF parsing, role matching, and user isolation."""

from fastapi.testclient import TestClient

from tests.conftest import build_sample_cv_pdf


def test_cv_upload_parse_and_compare(client: TestClient, auth_headers: dict[str, str]):
    pdf_bytes = build_sample_cv_pdf()
    resp = client.post(
        "/api/cv/upload",
        headers=auth_headers,
        files={"file": ("sara_cv.pdf", pdf_bytes, "application/pdf")},
        data={"target_role_slug": "ai-ml-engineer"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["candidate_name"] == "Sara Al-Mansoor"
    assert body["email"] == "sara.mansoor@example.edu"
    skill_names = {s["skill_name"] for s in body["skills"]}
    assert "Python" in skill_names
    assert "PyTorch" in skill_names
    assert "FastAPI" in skill_names
    assert len(body["education"]) >= 1
    assert len(body["experience"]) >= 1
    assert body["skill_match"]["match_score"] > 0

    # List CVs
    lst = client.get("/api/cv/", headers=auth_headers)
    assert lst.status_code == 200
    assert len(lst.json()) == 1

    # Compare against another role
    cv_id = body["id"]
    cmp_resp = client.post(
        f"/api/cv/{cv_id}/compare",
        headers=auth_headers,
        json={"job_role_slug": "backend-developer"},
    )
    assert cmp_resp.status_code == 200
    assert cmp_resp.json()["skill_match"]["job_role_slug"] == "backend-developer"


def test_cv_rejects_non_pdf_and_isolates_users(client: TestClient, auth_headers: dict[str, str]):
    bad = client.post(
        "/api/cv/upload",
        headers=auth_headers,
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad.status_code == 400

    fake_pdf = client.post(
        "/api/cv/upload",
        headers=auth_headers,
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert fake_pdf.status_code == 400

    # Upload valid CV as user 1
    pdf_bytes = build_sample_cv_pdf()
    up = client.post(
        "/api/cv/upload",
        headers=auth_headers,
        files={"file": ("cv1.pdf", pdf_bytes, "application/pdf")},
    )
    cv_id = up.json()["id"]

    # Register user 2 and try accessing user 1's CV
    client.post(
        "/api/auth/register",
        json={
            "email": "user2@example.com",
            "full_name": "User Two",
            "password": "Password123!",
        },
    )
    token2 = client.post(
        "/api/auth/login",
        json={"email": "user2@example.com", "password": "Password123!"},
    ).json()["access_token"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    forbidden_get = client.get(f"/api/cv/{cv_id}/analysis", headers=headers2)
    assert forbidden_get.status_code == 404
