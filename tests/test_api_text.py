import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_analyze_text_extracts_and_matches_skills():
    response = client.post(
        "/analyze/text",
        json={
            "vacancy_text": "We need Python, FastAPI, PostgreSQL and Docker.",
            "candidate_skills": ["python", "Postgres", "Java"],
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "matched_skills": ["postgresql", "python"],
        "missing_skills": ["docker", "fastapi"],
        "match_percentage": 50.0,
    }


def test_analyze_text_without_known_skills_returns_422():
    response = client.post(
        "/analyze/text",
        json={"vacancy_text": "We are looking for a friendly barista."},
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "No known skills found in vacancy text"}


@pytest.mark.parametrize("text", ["", "   ", "a" * 20_001])
def test_analyze_text_rejects_invalid_text(text):
    response = client.post("/analyze/text", json={"vacancy_text": text})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "vacancy_text"]
