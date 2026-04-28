import json
import re
from decimal import Decimal
from typing import Any

from asgiref.sync import sync_to_async
from django.conf import settings

from apps.rag.bias import DEFAULT_SKILL_KEYWORDS, extract_leadership_signals, extract_skill_hits
from apps.rag.prompts import (
    CANDIDATE_PROFILE_EXTRACTION_PROMPT,
    INTERVIEW_QUESTIONS_PROMPT,
    MATCH_EXPLANATION_PROMPT,
)


def get_chat_model():
    if not settings.GROQ_API_KEY:
        return None

    from langchain_groq import ChatGroq

    return ChatGroq(
        model=settings.GROQ_MODEL,
        temperature=0,
        max_retries=2,
        api_key=settings.GROQ_API_KEY,
    )


def generate_candidate_profile_sync(resume_text: str) -> dict[str, Any]:
    llm = get_chat_model()
    if llm is None:
        return _heuristic_profile(resume_text)

    prompt = CANDIDATE_PROFILE_EXTRACTION_PROMPT.format(resume_text=resume_text[:18000])
    response = llm.invoke(prompt)
    parsed = _parse_json(response.content)
    return _merge_profile_defaults(parsed or _heuristic_profile(resume_text))


def generate_match_explanation_sync(
    *,
    candidate,
    job,
    scores: dict[str, float],
    evidence: list[str],
    missing_skills: list[str],
) -> dict[str, Any]:
    llm = get_chat_model()
    if llm is None:
        return {
            "summary": f"{candidate.display_name} scored {scores['final_score']:.2f} for {job.title}.",
            "strengths": [f"Matched skill: {skill}" for skill in scores.get("matched_skills", [])],
            "gaps": [f"Missing or weak evidence: {skill}" for skill in missing_skills],
            "evidence": evidence[:4],
        }

    prompt = MATCH_EXPLANATION_PROMPT.format(
        job_text=f"{job.title}\n{job.description}",
        candidate_text=f"{candidate.current_title}\n{candidate.profile_summary}",
        scores=json.dumps(scores, default=_json_default),
        evidence=json.dumps(evidence[:8]),
        missing_skills=json.dumps(missing_skills),
    )
    response = llm.invoke(prompt)
    return _parse_json(response.content) or {
        "summary": response.content,
        "strengths": [],
        "gaps": missing_skills,
        "evidence": evidence[:4],
    }


async def generate_interview_questions(
    *,
    candidate,
    job=None,
    focus_areas: list[str] | None = None,
    question_count: int = 6,
) -> list[dict[str, str]]:
    return await sync_to_async(generate_interview_questions_sync)(
        candidate=candidate,
        job=job,
        focus_areas=focus_areas or [],
        question_count=question_count,
    )


def generate_interview_questions_sync(
    *,
    candidate,
    job=None,
    focus_areas: list[str] | None = None,
    question_count: int = 6,
) -> list[dict[str, str]]:
    focus_areas = focus_areas or []
    candidate_context = _candidate_context(candidate)
    job_context = f"{job.title}\n{job.description}" if job else "No specific job supplied."

    llm = get_chat_model()
    if llm is None:
        return _fallback_questions(candidate, job, focus_areas, question_count)

    prompt = INTERVIEW_QUESTIONS_PROMPT.format(
        candidate_context=candidate_context[:6000],
        job_context=job_context[:6000],
        focus_areas=", ".join(focus_areas) or "job fit, delivery depth, collaboration",
        count=question_count,
    )
    response = llm.invoke(prompt)
    parsed = _parse_json(response.content)
    if isinstance(parsed, list):
        return parsed[:question_count]
    return _fallback_questions(candidate, job, focus_areas, question_count)


def _heuristic_profile(text: str) -> dict[str, Any]:
    clean_text = text or ""
    email = _first_match(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", clean_text, re.IGNORECASE)
    phone = _first_match(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)", clean_text)
    name = _guess_name(clean_text)
    skills = extract_skill_hits(clean_text, DEFAULT_SKILL_KEYWORDS)
    leadership = extract_leadership_signals(clean_text)
    years = _guess_years(clean_text)

    return _merge_profile_defaults(
        {
            "first_name": name[0],
            "last_name": name[1],
            "email": email,
            "phone": phone,
            "current_title": _guess_title(clean_text),
            "years_experience": years,
            "location": "",
            "profile_summary": clean_text[:700],
            "skill_tags": skills,
            "leadership_signals": leadership,
        }
    )


def _merge_profile_defaults(profile: dict[str, Any]) -> dict[str, Any]:
    defaults = {
        "first_name": "",
        "last_name": "",
        "email": "",
        "phone": "",
        "current_title": "",
        "years_experience": 0,
        "location": "",
        "profile_summary": "",
        "skill_tags": [],
        "leadership_signals": [],
    }
    defaults.update(profile or {})
    return defaults


def _parse_json(content: str) -> Any:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", content, flags=re.DOTALL)
        if not match:
            return None
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return None


def _json_default(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Unsupported JSON type: {type(value)!r}")


def _first_match(pattern: str, text: str, flags: int = 0) -> str:
    match = re.search(pattern, text, flags)
    return match.group(0).strip() if match else ""


def _guess_name(text: str) -> tuple[str, str]:
    for line in text.splitlines()[:8]:
        line = line.strip()
        if not line or any(char.isdigit() for char in line) or "@" in line:
            continue
        words = [word for word in re.split(r"\s+", line) if word.isalpha()]
        if 1 <= len(words) <= 4:
            return words[0][:120], " ".join(words[1:])[:120]
    return "", ""


def _guess_title(text: str) -> str:
    title_keywords = ["engineer", "developer", "architect", "manager", "lead", "analyst", "consultant"]
    for line in text.splitlines()[:30]:
        lowered = line.lower()
        if any(keyword in lowered for keyword in title_keywords):
            return line.strip()[:180]
    return ""


def _guess_years(text: str) -> float:
    matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", text, flags=re.IGNORECASE)
    if not matches:
        return 0
    return max(float(value) for value in matches)


def _candidate_context(candidate) -> str:
    chunks = list(candidate.chunks.order_by("-created_at").values_list("sanitized_text", flat=True)[:8])
    return "\n\n".join(
        [
            candidate.current_title,
            candidate.profile_summary,
            "Skills: " + ", ".join(candidate.skill_tags or []),
            "Leadership: " + ", ".join(candidate.leadership_signals or []),
            *chunks,
        ]
    )


def _fallback_questions(candidate, job, focus_areas: list[str], question_count: int) -> list[dict[str, str]]:
    skills = focus_areas or list(candidate.skill_tags or [])[:4] or ["relevant experience", "technical depth", "collaboration"]
    questions = []
    for skill in skills:
        questions.append(
            {
                "question": f"Tell me about a recent project where you used {skill}. What was your direct contribution?",
                "reason": "Validates claimed experience with concrete evidence.",
                "target_signal": skill,
            }
        )
    if job and getattr(job, "leadership_required", False):
        questions.append(
            {
                "question": "Describe a time you led a team through a delivery risk or technical disagreement.",
                "reason": "Checks leadership evidence against the role requirement.",
                "target_signal": "leadership",
            }
        )
    questions.append(
        {
            "question": "What is a technical tradeoff you made recently, and how did you measure whether it worked?",
            "reason": "Tests practical engineering judgment.",
            "target_signal": "decision quality",
        }
    )
    return questions[:question_count]

