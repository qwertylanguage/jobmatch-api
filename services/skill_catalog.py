import re

# Canonical skill name -> other spellings found in vacancies.
SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "java": ("자바",),
    "python": ("파이썬",),
    "javascript": ("자바스크립트",),
    "typescript": (),
    "kotlin": ("코틀린",),
    "go": ("golang",),
    "c++": (),
    "c#": (),
    "sql": (),
    "spring": ("spring framework", "스프링"),
    "spring boot": ("springboot", "스프링 부트", "스프링부트"),
    "spring security": (),
    "hibernate": (),
    "jpa": ("spring data jpa",),
    "fastapi": ("fast api",),
    "django": ("장고", "drf", "django rest framework"),
    "flask": (),
    "node.js": ("nodejs", "node js"),
    "react": ("react.js", "reactjs", "리액트"),
    "postgresql": ("postgres", "postgre sql"),
    "mysql": (),
    "mongodb": ("mongo",),
    "redis": (),
    "kafka": ("apache kafka", "카프카"),
    "rabbitmq": (),
    "docker": ("도커",),
    "kubernetes": ("k8s", "쿠버네티스"),
    "aws": ("amazon web services",),
    "gcp": ("google cloud", "google cloud platform"),
    "azure": (),
    "linux": ("리눅스",),
    "git": (),
    "ci/cd": ("ci / cd", "cicd"),
    "rest api": ("rest apis", "restful api", "restful apis", "restful"),
    "graphql": (),
    "websocket": ("websockets",),
    "llm": ("llms", "large language model", "large language models"),
    "rag": ("retrieval-augmented generation", "retrieval augmented generation"),
    "spring batch": (),
    "spring cloud": (),
    "spring webflux": ("webflux",),
    "mybatis": ("마이바티스",),
    "querydsl": (),
    "gradle": (),
    "maven": (),
    "junit": (),
    "nestjs": ("nest.js",),
    "next.js": ("nextjs",),
    "mariadb": (),
    "oracle": ("오라클",),
    "elasticsearch": ("elastic search",),
    "opensearch": (),
    "sqs": (),
    "grpc": (),
    "mqtt": (),
    "jwt": (),
    "microservices": ("microservice", "msa", "마이크로서비스"),
    "gitlab": (),
    "github actions": (),
    "jenkins": ("젠킨스",),
    "argocd": ("argo cd",),
    "terraform": (),
    "nginx": (),
    "grafana": (),
    "prometheus": (),
    "datadog": (),
    "elk": ("elk stack",),
    "sqlalchemy": (),
    "pandas": (),
    "celery": (),
    "etl": (),
    "openai": (),
    "anthropic": (),
    "gemini": (),
    "langchain": (),
    "langgraph": (),
    "mcp": ("model context protocol",),
    "prompt engineering": (),
    "vector database": ("vector databases", "vector db", "pgvector"),
    "swagger": ("openapi",),
    "asyncio": (),
    "tdd": (),
    "gin": (),
    "flutter": (),
}

# Everyday English words: accepted as a candidate skill, not searched in text.
AMBIGUOUS_IN_TEXT = {"go"}

_CANONICAL_BY_SPELLING = {
    spelling: canonical
    for canonical, aliases in SKILL_ALIASES.items()
    for spelling in (canonical, *aliases)
}

# Longest first, so "spring boot" wins over "spring".
_SEARCHABLE = sorted(
    _CANONICAL_BY_SPELLING.keys() - AMBIGUOUS_IN_TEXT,
    key=len,
    reverse=True,
)

# Latin-only boundaries: "Java" is not found in "JavaScript",
# but is found in "Java17" and in Korean "Java를".
_SKILL_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    + "|".join(re.escape(spelling) for spelling in _SEARCHABLE)
    + r")(?![A-Za-z+#])",
    re.IGNORECASE,
)


def normalize_skill(skill: str) -> str:
    cleaned = " ".join(skill.lower().split())
    return _CANONICAL_BY_SPELLING.get(cleaned, cleaned)


def extract_skills(text: str) -> list[str]:
    single_spaced = " ".join(text.split())
    found = _SKILL_PATTERN.findall(single_spaced)
    return sorted({normalize_skill(spelling) for spelling in found})
