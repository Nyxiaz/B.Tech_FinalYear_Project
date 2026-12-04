
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

STUDENT_EMAIL = "student@ovia.edu"
STUDENT_PASSWORD = "Student@ovia2026"


def get_student_headers():
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": STUDENT_EMAIL,
            "password": STUDENT_PASSWORD,
        },
    )
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def get_first_quiz():
    response = client.get("/api/v1/quizzes")
    assert response.status_code == 200

    quizzes = response.json()
    assert len(quizzes) > 0

    return quizzes[0]


def test_get_all_quizzes():
    response = client.get("/api/v1/quizzes")

    assert response.status_code == 200

    quizzes = response.json()
    assert isinstance(quizzes, list)
    assert len(quizzes) > 0

    quiz = quizzes[0]

    assert "id" in quiz
    assert "title" in quiz
    assert "category" in quiz
    assert "question_count" in quiz
    assert "passing_score" in quiz


def test_filter_quizzes_by_category():
    quiz = get_first_quiz()
    category = quiz["category"]

    response = client.get(
        "/api/v1/quizzes",
        params={"category": category},
    )

    assert response.status_code == 200

    quizzes = response.json()

    for item in quizzes:
        assert item["category"] == category


def test_filter_quizzes_invalid_category():
    response = client.get(
        "/api/v1/quizzes",
        params={"category": "invalid_category"},
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_quiz_details():
    quiz = get_first_quiz()

    response = client.get(
        f"/api/v1/quizzes/{quiz['id']}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == quiz["id"]
    assert "title" in data
    assert "questions" in data
    assert isinstance(data["questions"], list)


def test_quiz_detail_hides_correct_answers():
    quiz = get_first_quiz()

    response = client.get(
        f"/api/v1/quizzes/{quiz['id']}"
    )

    assert response.status_code == 200

    questions = response.json()["questions"]

    for question in questions:
        assert "correct_answer" not in question


def test_quiz_question_fields():
    quiz = get_first_quiz()

    response = client.get(
        f"/api/v1/quizzes/{quiz['id']}"
    )

    assert response.status_code == 200

    for question in response.json()["questions"]:
        assert "id" in question
        assert "question_text" in question
        assert "question_type" in question
        assert "options" in question
        assert "points" in question


def test_get_nonexistent_quiz():
    response = client.get("/api/v1/quizzes/999999")

    assert response.status_code == 404


def test_get_quiz_attempts_without_authentication():
    response = client.get("/api/v1/quizzes/attempts/me")

    assert response.status_code == 401


def test_submit_quiz_without_authentication():
    quiz = get_first_quiz()

    response = client.post(
        f"/api/v1/quizzes/{quiz['id']}/submit",
        json={"responses": []},
    )

    assert response.status_code == 401


def test_submit_quiz_with_empty_responses():
    headers = get_student_headers()
    quiz = get_first_quiz()

    response = client.post(
        f"/api/v1/quizzes/{quiz['id']}/submit",
        json={"responses": []},
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["quiz_id"] == quiz["id"]
    assert data["quiz_title"] == quiz["title"]
    assert data["score"] == 0
    assert data["percentage"] == 0
    assert "total_points" in data
    assert "passed" in data
    assert "results" in data

    for result in data["results"]:
        assert result["selected_answer"] == "No answer"
        assert result["is_correct"] is False
        assert result["points_earned"] == 0


def test_submit_nonexistent_quiz():
    headers = get_student_headers()

    response = client.post(
        "/api/v1/quizzes/999999/submit",
        json={"responses": []},
        headers=headers,
    )

    assert response.status_code == 404


def test_quiz_attempt_history():
    headers = get_student_headers()
    quiz = get_first_quiz()

    # Create an attempt first
    submit_response = client.post(
        f"/api/v1/quizzes/{quiz['id']}/submit",
        json={"responses": []},
        headers=headers,
    )

    assert submit_response.status_code == 200

    attempt_id = submit_response.json()["id"]

    # Retrieve attempt history
    history_response = client.get(
        "/api/v1/quizzes/attempts/me",
        headers=headers,
    )

    assert history_response.status_code == 200

    history = history_response.json()

    assert isinstance(history, list)
    assert any(
        attempt["id"] == attempt_id
        for attempt in history
    )


def test_invalid_quiz_submission_format():
    headers = get_student_headers()
    quiz = get_first_quiz()

    response = client.post(
        f"/api/v1/quizzes/{quiz['id']}/submit",
        json={"responses": "invalid"},
        headers=headers,
    )

    assert response.status_code == 422
