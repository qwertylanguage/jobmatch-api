from collections import Counter
from collections.abc import Iterable


def find_skill_gaps(
    analyses: Iterable[tuple[str, list[str]]],
    limit: int,
) -> dict:
    # Rows come oldest first, so the latest analysis of a vacancy wins.
    latest = {text: missing for text, missing in analyses}
    total = len(latest)

    counts = Counter(skill for missing in latest.values() for skill in missing)
    top = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]

    return {
        "total_vacancies": total,
        "gaps": [
            {
                "skill": skill,
                "vacancies": count,
                "percentage": round(count / total * 100, 2),
            }
            for skill, count in top
        ],
    }
