
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_student_token():
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student@ovia.edu",
            "password": "Student@ovia2026"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

def get_admin_token():
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@ovia.edu",
            "password": "Admin@ovia2026"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

def test_student_dashboard_data():
    token = get_student_token()

    response = client.get(
        "/api/v1/progress/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "stats" in data
    assert "revisions_needed" in data
    assert "recent_activities" in data
    assert "continue_lesson" in data

    stats = data["stats"]

    expected_fields = [
        "total_lessons",
        "completed_lessons",
        "completion_percentage",
        "total_quizzes_attempted",
        "average_quiz_score",
        "total_practice_attempts",
        "practice_accuracy_percentage"
    ]

    for field in expected_fields:
        assert field in stats
        assert isinstance(stats[field], (int, float))

def test_student_dashboard_without_token():
    response = client.get("/api/v1/progress/me")

    assert response.status_code == 401

def test_admin_dashboard_overview():
    token = get_admin_token()

    response = client.get(
        "/api/v1/admin/overview",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    data = response.json()

    expected_fields = [
        "total_users",
        "student_count",
        "teacher_count",
        "admin_count",
        "total_lessons",
        "total_quizzes",
        "total_practice_attempts",
        "total_quiz_attempts",
        "database_status",
        "model_status",
        "rag_status"
    ]

    for field in expected_fields:
        assert field in data

    assert isinstance(data["total_users"], int)
    assert isinstance(data["student_count"], int)
    assert isinstance(data["total_lessons"], int)

    assert isinstance(data["database_status"], str)
    assert isinstance(data["model_status"], str)
    assert isinstance(data["rag_status"], str)

def test_student_cannot_access_admin_dashboard():
    token = get_student_token()

    response = client.get(
        "/api/v1/admin/overview",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

def test_admin_can_view_users():
    token = get_admin_token()

    response = client.get(
        "/api/v1/admin/users",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    users = response.json()

    assert isinstance(users, list)

    if users:
        user = users[0]

        expected_fields = [
            "id",
            "email",
            "full_name",
            "role",
            "is_active",
            "created_at"
        ]

        for field in expected_fields:
            assert field in user

def test_admin_can_filter_users_by_role():
    token = get_admin_token()

    response = client.get(
        "/api/v1/admin/users?role=student",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    users = response.json()

    assert isinstance(users, list)

    for user in users:
        assert user["role"] == "student"

def test_admin_can_view_audit_logs():
    token = get_admin_token()

    response = client.get(
        "/api/v1/admin/audit-logs?limit=10",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    logs = response.json()

    assert isinstance(logs, list)
    assert len(logs) <= 10

    if logs:
        expected_fields = [
            "id",
            "user_id",
            "user_email",
            "action",
            "details",
            "ip_address",
            "created_at"
        ]

        for field in expected_fields:
            assert field in logs[0]

def test_admin_audit_logs_invalid_limit():
    token = get_admin_token()

    response = client.get(
        "/api/v1/admin/audit-logs?limit=500",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422