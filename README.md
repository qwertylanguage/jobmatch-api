# JobMatch API

REST API that reads a job vacancy, compares it with your skills and shows what you are missing,
both for one vacancy and across all vacancies you have analyzed.

## Features

- Extracts technical skills from vacancy text using a catalog of 84 skills and their aliases,
  including some Korean spellings
- Returns matched skills, missing skills and a match percentage
- Saves every text analysis to PostgreSQL
- Ranks the skills you are most often missing

## Stack

Python 3.12, FastAPI, Pydantic, SQLAlchemy, PostgreSQL 17, pytest, Docker Compose, GitHub Actions

## Run

Requires Docker.

```bash
docker compose up -d --build --wait
```

Interactive documentation: http://127.0.0.1:8000/docs

Stop with `docker compose down`. Saved data stays in a Docker volume.

The database credentials in `compose.yaml` are for local development only.

## API

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Application status |
| POST | `/analyze` | Compare two lists of skills (not saved) |
| POST | `/analyze/text` | Extract skills from vacancy text, compare and save |
| GET | `/skills/gaps?limit=10` | Most frequently missing skills |

```bash
curl -X POST http://127.0.0.1:8000/analyze/text \
  -H 'Content-Type: application/json' \
  -d '{"vacancy_text": "We need Python, FastAPI, PostgreSQL and Docker.", "candidate_skills": ["Python", "Docker"]}'
```

```json
{
  "matched_skills": ["docker", "python"],
  "missing_skills": ["fastapi", "postgresql"],
  "match_percentage": 50.0
}
```

With only this vacancy saved, `GET /skills/gaps` returns:

```json
{
  "total_vacancies": 1,
  "gaps": [
    {"skill": "fastapi", "vacancies": 1, "percentage": 100.0},
    {"skill": "postgresql", "vacancies": 1, "percentage": 100.0}
  ]
}
```

## Tests

Tests use in-memory SQLite, so no database server is needed.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## Limitations

- Skill extraction is dictionary based: skills outside the catalog are not found
- "Go" is not detected in free text because it is a common English word ("Golang" is)
- Required and optional skills are not distinguished
- Gaps are based on saved results: after your skills change, analyze old vacancies again
- `/health` does not check the database connection
