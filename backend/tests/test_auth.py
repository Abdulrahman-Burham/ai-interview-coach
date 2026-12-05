"""Authentication, profile, and user data isolation tests."""

from fastapi.testclient import TestClient


def test_register_login_and_me(client: TestClient):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "alice@university.edu",
            "full_name": "Alice Hassan",
            "password": "SecurePass123!",
            "preferred_language": "en",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["email"] == "alice@university.edu"
    assert data["full_name"] == "Alice Hassan"
    assert "hashed_password" not in data

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={
            "email": "alice@university.edu",
            "full_name": "Alice Duplicate",
            "password": "SecurePass123!",
        },
    )
    assert dup.status_code == 400

    # Login succeeds
    login = client.post(
        "/api/auth/login",
        json={"email": "alice@university.edu", "password": "SecurePass123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    # /me returns user profile
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "alice@university.edu"
    assert me.json()["profile"]["camera_consent"] is False


def test_invalid_login_and_missing_auth(client: TestClient):
    res = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "wrong"},
    )
    assert res.status_code == 401

    me = client.get("/api/auth/me")
    assert me.status_code == 401


def test_update_profile_and_consent(client: TestClient, auth_headers: dict[str, str]):
    upd = client.put(
        "/api/users/profile",
        headers=auth_headers,
        json={
            "headline": "AI Senior Student",
            "target_role": "ai-ml-engineer",
            "university": "Cairo University",
            "camera_consent": True,
            "microphone_consent": True,
            "data_retention_days": 14,
        },
    )
    assert upd.status_code == 200
    profile = upd.json()["profile"]
    assert profile["headline"] == "AI Senior Student"
    assert profile["camera_consent"] is True
    assert profile["data_retention_days"] == 14
