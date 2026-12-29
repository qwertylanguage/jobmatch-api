import pytest

from services.skill_catalog import extract_skills, normalize_skill


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Java 17, Spring Boot and Postgres", ["java", "postgresql", "spring boot"]),
        ("JavaScript developer", ["javascript"]),
        ("Python3, K8s, CI/CD.", ["ci/cd", "kubernetes", "python"]),
        ("C++ or C#", ["c#", "c++"]),
        ("Java를 사용한 스프링 부트 개발, 도커", ["docker", "java", "spring boot"]),
        ("Ищем Python-разработчика (FastAPI)", ["fastapi", "python"]),
        ("Spring\n  Boot", ["spring boot"]),
        ("Ready to go the extra mile", []),
    ],
)
def test_extract_skills(text, expected):
    assert extract_skills(text) == expected


@pytest.mark.parametrize(
    ("skill", "expected"),
    [
        (" Postgres ", "postgresql"),
        ("K8S", "kubernetes"),
        ("Golang", "go"),
        ("Elixir", "elixir"),
    ],
)
def test_normalize_skill(skill, expected):
    assert normalize_skill(skill) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Java/Kotlin·Spring Boot, JPA, MyBatis, QueryDSL",
            ["java", "jpa", "kotlin", "mybatis", "querydsl", "spring boot"],
        ),
        ("AWS SQS 및 MSA 환경", ["aws", "microservices", "sqs"]),
        ("GitLab 기반 CI/CD", ["ci/cd", "gitlab"]),
        ("K8s, Docker 환경에서의 RESTful API", ["docker", "kubernetes", "rest api"]),
        ("Django REST Framework, Celery", ["celery", "django"]),
        ("MCP servers, RAG and vector databases", ["mcp", "rag", "vector database"]),
    ],
)
def test_extract_skills_from_real_vacancy_phrases(text, expected):
    assert extract_skills(text) == expected
