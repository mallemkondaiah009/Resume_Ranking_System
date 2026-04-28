import re
from collections.abc import Iterable


SENSITIVE_LINE_PATTERNS = [
    r"\b(date of birth|dob|age|gender|sex|marital status|nationality|citizenship)\b\s*:?.*",
    r"\b(religion|race|ethnicity|caste|disability|photo|headshot)\b\s*:?.*",
    r"\b(home address|address|street|apartment|zip code|postal code)\b\s*:?.*",
]

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")


DEFAULT_SKILL_KEYWORDS = [
    "python",
    "django",
    "django rest framework",
    "drf",
    "fastapi",
    "postgresql",
    "postgres",
    "pgvector",
    "redis",
    "celery",
    "aws",
    "ec2",
    "s3",
    "lambda",
    "docker",
    "kubernetes",
    "terraform",
    "react",
    "next.js",
    "typescript",
    "leadership",
    "mentoring",
    "team lead",
    "project management",
    "architecture",
]

LEADERSHIP_KEYWORDS = [
    "leadership",
    "team lead",
    "tech lead",
    "managed",
    "mentored",
    "coached",
    "hiring",
    "roadmap",
    "stakeholder",
    "owned",
    "cross-functional",
]


def sanitize_text_for_ranking(text: str, *, candidate=None) -> str:
    sanitized = EMAIL_RE.sub("[email removed]", text or "")
    sanitized = PHONE_RE.sub("[phone removed]", sanitized)

    if candidate is not None:
        for value in [getattr(candidate, "first_name", ""), getattr(candidate, "last_name", ""), getattr(candidate, "email", ""), getattr(candidate, "phone", "")]:
            if value:
                sanitized = re.sub(re.escape(str(value)), "[identity removed]", sanitized, flags=re.IGNORECASE)

    lines = []
    for line in sanitized.splitlines():
        if any(re.search(pattern, line, flags=re.IGNORECASE) for pattern in SENSITIVE_LINE_PATTERNS):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def normalize_skill(skill: str) -> str:
    return re.sub(r"\s+", " ", skill.strip().lower())


def extract_skill_hits(text: str, skills: Iterable[str] | None = None) -> list[str]:
    haystack = f" {normalize_skill(text or '')} "
    candidates = list(skills or DEFAULT_SKILL_KEYWORDS)
    hits = []
    for skill in candidates:
        normalized = normalize_skill(skill)
        if not normalized:
            continue
        if re.search(rf"(?<![a-z0-9.+#-]){re.escape(normalized)}(?![a-z0-9.+#-])", haystack):
            hits.append(skill)
    return sorted(set(hits), key=lambda value: value.lower())


def extract_leadership_signals(text: str) -> list[str]:
    return extract_skill_hits(text, LEADERSHIP_KEYWORDS)

