
from services.skill_matcher import match_skills


def test_matching_skills():
    result = match_skills(
        ["Java", "Python", "Docker"],
        ["Java", "Docker"],
    )

    assert result["matched_skills"] == ["docker", "java"]
    assert result["missing_skills"] == ["python"]
    assert result["match_percentage"] == 66.67


def test_no_matching_skills():
    result = match_skills(
        ["Java", "Spring Boot"],
        ["Python", "Django"],
    )

    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["java", "spring boot"]
    assert result["match_percentage"] == 0.0


def test_all_skills_match():
    result = match_skills(
        ["Java", "Docker"],
        ["Java", "Docker", "Python"],
    )

    assert result["matched_skills"] == ["docker", "java"]
    assert result["missing_skills"] == []
    assert result["match_percentage"] == 100.0


def test_duplicate_and_case_insensitive_skills():
    result = match_skills(
        ["Java", "JAVA", "Docker"],
        ["java", "docker", "Python"],
    )

    assert result["matched_skills"] == ["docker", "java"]
    assert result["missing_skills"] == []
    assert result["match_percentage"] == 100.0


def test_empty_required_skills():
    result = match_skills([], ["Java"])

    assert result["matched_skills"] == []
    assert result["missing_skills"] == []
    assert result["match_percentage"] == 0.0
