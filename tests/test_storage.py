from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Analysis
from main import app

client = TestClient(app)


def saved_analyses(engine):
    with Session(engine) as session:
        return session.scalars(select(Analysis)).all()


def test_analyze_text_saves_result(test_engine):
    response = client.post(
        "/analyze/text",
        json={
            "vacancy_text": "Python and Docker",
            "candidate_skills": ["Python"],
        },
    )

    assert response.status_code == 200
    [analysis] = saved_analyses(test_engine)
    assert analysis.vacancy_text == "Python and Docker"
    assert analysis.required_skills == ["docker", "python"]
    assert analysis.missing_skills == ["docker"]
    assert analysis.match_percentage == 50.0
    assert analysis.created_at is not None


def test_analyze_text_without_skills_saves_nothing(test_engine):
    client.post("/analyze/text", json={"vacancy_text": "Friendly barista"})

    assert saved_analyses(test_engine) == []
