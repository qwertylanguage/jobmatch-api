import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def analyze(text, candidate_skills):
    response = client.post(
        "/analyze/text",
        json={"vacancy_text": text, "candidate_skills": candidate_skills},
    )
    assert response.status_code == 200


def test_gaps_are_empty_without_analyses():
    response = client.get("/skills/gaps")

    assert response.status_code == 200
    assert response.json() == {"total_vacancies": 0, "gaps": []}


def test_gaps_are_sorted_by_vacancy_count():
    analyze("Python and Docker", ["Python"])
    analyze("Docker and AWS", [])

    assert client.get("/skills/gaps").json() == {
        "total_vacancies": 2,
        "gaps": [
            {"skill": "docker", "vacancies": 2, "percentage": 100.0},
            {"skill": "aws", "vacancies": 1, "percentage": 50.0},
        ],
    }


def test_same_vacancy_is_counted_once_using_latest_analysis():
    analyze("Python and Docker", [])
    analyze("Python and Docker", ["Python"])

    assert client.get("/skills/gaps").json() == {
        "total_vacancies": 1,
        "gaps": [{"skill": "docker", "vacancies": 1, "percentage": 100.0}],
    }


def test_gaps_respect_limit():
    analyze("Python, Docker, AWS", [])

    gaps = client.get("/skills/gaps", params={"limit": 2}).json()["gaps"]

    assert [gap["skill"] for gap in gaps] == ["aws", "docker"]


@pytest.mark.parametrize("limit", [0, 101])
def test_gaps_reject_invalid_limit(limit):
    assert client.get("/skills/gaps", params={"limit": limit}).status_code == 422
