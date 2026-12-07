
import uuid

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def generate_test_email():
    return f"pytest_{uuid.uuid4().hex[:10]}@ovia.edu"


def test_user_registration():
    """Verify that a new student can register successfully."""

    email = generate_test_email()

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Pytest Student",
            "password": "Test@123456",
            "role": "student"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == email
    assert data["user"]["role"] == "student"


def test_duplicate_email_registration():
    """Verify that duplicate email registration is rejected."""

    email = generate_test_email()

    user_data = {
        "email": email,
        "full_name": "Duplicate Test",
        "password": "Test@123456",
        "role": "student"
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert second_response.status_code == 400
    assert "already exists" in second_response.json()["detail"]


def test_registration_invalid_email():
    """Verify that invalid email addresses are rejected."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email",
            "full_name": "Test Student",
            "password": "Test@123456",
            "role": "student"
        }
    )

    assert response.status_code == 422


def test_registration_short_password():
    """Verify that passwords shorter than 6 characters are rejected."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": generate_test_email(),
            "full_name": "Test Student",
            "password": "123",
            "role": "student"
        }
    )

    assert response.status_code == 422


def test_get_user_profile():
    """Verify that an authenticated student can access their profile."""

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student@ovia.edu",
            "password": "Student@ovia2026"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = client.get(
        "/api/v1/auth/me",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "student@ovia.edu"
    assert data["role"] == "student"
    assert "full_name" in data
    assert "is_active" in data


def test_get_profile_without_token():
    """Verify that unauthenticated users cannot access profiles."""

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
