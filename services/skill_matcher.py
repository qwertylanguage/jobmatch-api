from services.skill_catalog import normalize_skill


def match_skills(
    required_skills: list[str],
    candidate_skills: list[str],
) -> dict:
    required = {normalize_skill(skill) for skill in required_skills if skill.strip()}
    candidate = {normalize_skill(skill) for skill in candidate_skills if skill.strip()}

    matched = sorted(required & candidate)
    missing = sorted(required - candidate)

    percentage = (
        round(len(matched) / len(required) * 100, 2)
        if required
        else 0.0
    )

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percentage": percentage,
    }
