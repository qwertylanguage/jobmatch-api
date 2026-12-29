from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import AfterValidator, BaseModel, Field, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Analysis, create_tables, get_session
from services.skill_catalog import extract_skills
from services.skill_gaps import find_skill_gaps
from services.skill_matcher import match_skills


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="JobMatch API",
    description="REST API for analyzing job vacancies and matching technical skills",
    version="0.2.0",
)


def clean_skills(skills: list[str]) -> list[str]:
    cleaned = [skill.strip() for skill in skills]

    if not all(cleaned):
        raise ValueError("Skill name cannot be empty")

    return cleaned


SkillList = Annotated[list[str], AfterValidator(clean_skills)]
VacancyText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000),
]


class AnalyzeRequest(BaseModel):
    required_skills: SkillList = Field(min_length=1)
    candidate_skills: SkillList = Field(default_factory=list)


class AnalyzeTextRequest(BaseModel):
    vacancy_text: VacancyText
    candidate_skills: SkillList = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    matched_skills: list[str]
    missing_skills: list[str]
    match_percentage: float = Field(ge=0, le=100)


class SkillGap(BaseModel):
    skill: str
    vacancies: int
    percentage: float = Field(ge=0, le=100)


class SkillGapsResponse(BaseModel):
    total_vacancies: int
    gaps: list[SkillGap]


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_skills(request: AnalyzeRequest):
    return match_skills(
        request.required_skills,
        request.candidate_skills,
    )


@app.post("/analyze/text", response_model=AnalyzeResponse)
def analyze_vacancy_text(
    request: AnalyzeTextRequest,
    session: Session = Depends(get_session),
):
    required_skills = extract_skills(request.vacancy_text)

    if not required_skills:
        raise HTTPException(
            status_code=422,
            detail="No known skills found in vacancy text",
        )

    result = match_skills(required_skills, request.candidate_skills)

    session.add(
        Analysis(
            vacancy_text=request.vacancy_text,
            required_skills=required_skills,
            candidate_skills=request.candidate_skills,
            **result,
        )
    )
    session.commit()

    return result


@app.get("/skills/gaps", response_model=SkillGapsResponse)
def skill_gaps(
    limit: int = Query(default=10, ge=1, le=100),
    session: Session = Depends(get_session),
):
    rows = session.execute(
        select(Analysis.vacancy_text, Analysis.missing_skills).order_by(Analysis.id)
    ).all()

    return find_skill_gaps(rows, limit)
