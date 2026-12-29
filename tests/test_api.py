import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_returns_match_result():
    response = client.post(
        "/analyze",
        json={
            "required_skills": ["Java", "Python", "Docker"],
            "candidate_skills": ["Java", "Docker"],
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "matched_skills": ["docker", "java"],
        "missing_skills": ["python"],
        "match_percentage": 66.67,
    }


def test_analyze_normalizes_spaces_case_and_duplicates():
    response = client.post(
        "/analyze",
        json={
            "required_skills": ["  Java ", "JAVA", "Docker"],
            "candidate_skills": ["java"],
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "matched_skills": ["java"],
        "missing_skills": ["docker"],
        "match_percentage": 50.0,
    }


def test_analyze_without_candidate_skills_returns_zero_match():
    response = client.post("/analyze", json={"required_skills": ["Java"]})

    assert response.status_code == 200
    assert response.json() == {
        "matched_skills": [],
        "missing_skills": ["java"],
        "match_percentage": 0.0,
    }


@pytest.mark.parametrize(
    ("payload", "invalid_field"),
    [
        pytest.param({}, "required_skills", id="missing-required-skills"),
        pytest.param(
            {"required_skills": []},
            "required_skills",
            id="empty-required-skills",
        ),
        pytest.param(
            {"required_skills": ["Java", "   "]},
            "required_skills",
            id="blank-required-skill",
        ),
        pytest.param(
            {"required_skills": ["Java"], "candidate_skills": [""]},
            "candidate_skills",
            id="blank-candidate-skill",
        ),
        pytest.param(
            {"required_skills": "Java"},
            "required_skills",
            id="string-instead-of-list",
        ),
    ],
)
def test_analyze_rejects_invalid_request(payload, invalid_field):
    response = client.post("/analyze", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", invalid_field]


def test_openapi_describes_analyze_response():
    schema = client.get("/openapi.json").json()
    response = schema["paths"]["/analyze"]["post"]["responses"]["200"]

    assert response["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/AnalyzeResponse"
    }
