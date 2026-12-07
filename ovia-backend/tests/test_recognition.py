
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

    return {
        "Authorization": f"Bearer {token}"
    }


def get_valid_landmarks():
    return [
        {"x": 0.1, "y": 0.2, "z": 0.0}
        for _ in range(21)
    ]


def test_recognition_model_info():
    response = client.get(
        "/api/v1/recognition/model-info"
    )

    assert response.status_code == 200

    data = response.json()

    assert "is_configured" in data
    assert "model_type" in data
    assert "supported_classes" in data
    assert "classes_count" in data
    assert "metrics" in data

    assert data["model_type"] == (
        "RandomForest Landmark Classifier"
    )

    assert isinstance(data["supported_classes"], list)
    assert isinstance(data["classes_count"], int)
    assert data["classes_count"] >= 0


def test_recognition_predict_with_valid_landmarks():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": get_valid_landmarks(),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "predicted_sign" in data
    assert "confidence" in data
    assert "is_correct" in data
    assert "status" in data
    assert "feedback" in data
    assert "target_sign" in data
    assert "top_candidates" in data
    assert "inference_time_ms" in data

    assert isinstance(data["confidence"], (int, float))
    assert 0 <= data["confidence"] <= 1

    assert isinstance(data["is_correct"], bool)
    assert isinstance(data["feedback"], str)
    assert isinstance(data["top_candidates"], list)


def test_recognition_prediction_without_authentication():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": get_valid_landmarks(),
        },
    )

    # Recognition is available without login
    assert response.status_code == 200


def test_recognition_prediction_with_student_authentication():
    headers = get_student_headers()

    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": get_valid_landmarks(),
        },
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert "predicted_sign" in data
    assert "confidence" in data
    assert "status" in data


def test_recognition_missing_target_sign():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "landmarks": get_valid_landmarks(),
        },
    )

    assert response.status_code == 422


def test_recognition_invalid_landmark_format():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": [
                {"x": "invalid", "y": 0.2, "z": 0.0}
                for _ in range(21)
            ],
        },
    )

    assert response.status_code == 422


def test_recognition_invalid_landmark_missing_coordinate():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": [
                {"x": 0.1, "y": 0.2}
                for _ in range(21)
            ],
        },
    )

    # z has a default value of 0.0
    assert response.status_code == 200


def test_recognition_with_empty_landmarks():
    response = client.post(
        "/api/v1/recognition/predict",
        json={
            "target_sign": "A",
            "landmarks": [],
        },
    )

    # The request schema accepts an empty list.
    # The ML predictor decides how to handle it.
    assert response.status_code == 200

    data = response.json()

    assert "status" in data
    assert "feedback" in data


def test_recognition_missing_request_body():
    response = client.post(
        "/api/v1/recognition/predict",
    )

    assert response.status_code == 422
