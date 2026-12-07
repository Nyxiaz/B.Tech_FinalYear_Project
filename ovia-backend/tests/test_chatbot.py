
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def get_student_token():
    """Login and return student access token."""

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student@ovia.edu",
            "password": "Student@ovia2026"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_chatbot_empty_message():
    """Verify that messages shorter than 2 characters are rejected."""

    token = get_student_token()

    response = client.post(
        "/api/v1/chatbot/ask",
        json={"message": "A"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_chatbot_unauthorized_access():
    """Verify that unauthenticated users cannot access the chatbot."""

    response = client.post(
        "/api/v1/chatbot/ask",
        json={
            "message": "How do I perform the sign for A?"
        }
    )

    assert response.status_code == 401


def test_get_chat_sessions():
    """Verify that an authenticated student can retrieve chat history."""

    token = get_student_token()

    response = client.get(
        "/api/v1/chatbot/sessions",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    sessions = response.json()

    assert isinstance(sessions, list)


def test_chatbot_session_history():
    """Verify that chatbot questions and answers are saved in session history."""

    token = get_student_token()

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Submit a question to the AI tutor
    chat_response = client.post(
        "/api/v1/chatbot/ask",
        json={
            "message": "Explain the Indian Sign Language alphabet A."
        },
        headers=headers
    )

    assert chat_response.status_code == 200

    chat_data = chat_response.json()

    assert "session_id" in chat_data
    assert isinstance(chat_data["answer"], str)
    assert len(chat_data["answer"]) > 0
    assert "sources" in chat_data
    assert "is_grounded" in chat_data

    session_id = chat_data["session_id"]

    # Retrieve saved chat history
    history_response = client.get(
        "/api/v1/chatbot/sessions",
        headers=headers
    )

    assert history_response.status_code == 200

    sessions = history_response.json()

    # Find the session created by the question
    matching_sessions = [
        session for session in sessions
        if session["id"] == session_id
    ]

    assert len(matching_sessions) == 1

    messages = matching_sessions[0]["messages"]

    assert any(message["sender"] == "user" for message in messages)
    assert any(message["sender"] == "tutor" for message in messages)


def test_chat_sessions_without_authentication():
    """Verify that chat history requires authentication."""

    response = client.get("/api/v1/chatbot/sessions")

    assert response.status_code == 401
