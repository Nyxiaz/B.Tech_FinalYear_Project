
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

STUDENT_EMAIL = "student@ovia.edu"
STUDENT_PASSWORD = "Student@ovia2026"


def get_student_token():
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": STUDENT_EMAIL,
            "password": STUDENT_PASSWORD,
        },
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_get_all_published_lessons():
    response = client.get("/api/v1/lessons")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    for lesson in response.json():
        assert lesson["is_published"] is True
        assert "id" in lesson
        assert "title" in lesson
        assert "sign_label" in lesson
        assert "category" in lesson
        assert lesson["status"] == "not_started"


def test_get_lessons_by_alphabet_category():
    response = client.get(
        "/api/v1/lessons",
        params={"category": "alphabet"},
    )

    assert response.status_code == 200

    for lesson in response.json():
        assert lesson["category"] == "alphabet"


def test_get_lessons_by_number_category():
    response = client.get(
        "/api/v1/lessons",
        params={"category": "number"},
    )

    assert response.status_code == 200

    for lesson in response.json():
        assert lesson["category"] == "number"


def test_get_lessons_by_words_category():
    response = client.get(
        "/api/v1/lessons",
        params={"category": "words"},
    )

    assert response.status_code == 200

    for lesson in response.json():
        assert lesson["category"] == "words"


def test_get_lessons_with_invalid_category():
    response = client.get(
        "/api/v1/lessons",
        params={"category": "invalid_category"},
    )

    # The route does not restrict category values,
    # so an unknown category returns an empty list.
    assert response.status_code == 200
    assert response.json() == []


def test_get_lesson_by_id():
    lessons_response = client.get("/api/v1/lessons")

    assert lessons_response.status_code == 200

    lessons = lessons_response.json()

    if not lessons:
        return

    lesson_id = lessons[0]["id"]

    response = client.get(f"/api/v1/lessons/{lesson_id}")

    assert response.status_code == 200
    assert response.json()["id"] == lesson_id
    assert "title" in response.json()
    assert "instructions" in response.json()


def test_get_nonexistent_lesson():
    response = client.get("/api/v1/lessons/999999")

    assert response.status_code == 404


def test_authenticated_student_can_access_lesson():
    token = get_student_token()

    lessons_response = client.get("/api/v1/lessons")

    assert lessons_response.status_code == 200

    lessons = lessons_response.json()

    if not lessons:
        return

    lesson_id = lessons[0]["id"]

    response = client.get(
        f"/api/v1/lessons/{lesson_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["id"] == lesson_id
    assert response.json()["status"] in [
        "in_progress",
        "completed",
    ]


def test_student_can_mark_lesson_complete():
    token = get_student_token()

    lessons_response = client.get("/api/v1/lessons")

    assert lessons_response.status_code == 200

    lessons = lessons_response.json()

    if not lessons:
        return

    lesson_id = lessons[0]["id"]

    response = client.post(
        f"/api/v1/lessons/{lesson_id}/complete",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["lesson_id"] == lesson_id
    assert response.json()["status"] == "completed"


def test_mark_lesson_complete_without_authentication():
    lessons_response = client.get("/api/v1/lessons")

    assert lessons_response.status_code == 200

    lessons = lessons_response.json()

    if not lessons:
        return

    lesson_id = lessons[0]["id"]

    response = client.post(
        f"/api/v1/lessons/{lesson_id}/complete"
    )

    assert response.status_code == 401


def test_mark_nonexistent_lesson_complete():
    token = get_student_token()

    response = client.post(
        "/api/v1/lessons/999999/complete",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
