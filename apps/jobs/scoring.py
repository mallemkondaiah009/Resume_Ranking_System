from decimal import Decimal
from typing import Any

from apps.candidates.models import Candidate
from apps.rag.bias import extract_leadership_signals, normalize_skill
from apps.rag.llm import generate_interview_questions_sync, generate_match_explanation_sync
from apps.rag.retrievers import semantic_candidate_search_sync

from .models import CandidateMatch, Job


SEMANTIC_WEIGHT = 0.45
SKILL_WEIGHT = 0.30
EXPERIENCE_WEIGHT = 0.15
INTERVIEW_SIGNAL_WEIGHT = 0.10


def score_job_candidates(*, job_id: int, top_k: int = 10) -> dict[str, Any]:
    job = Job.objects.get(pk=job_id)
    required_skills = list(job.required_skills or [])
    query = _job_query(job)

    search_results = semantic_candidate_search_sync(
        query=query,
        top_k=max(top_k * 3, 20),
        required_skills=required_skills,
        bias_blind=job.bias_blind_mode,
    )

    saved_matches = []
    for result in search_results[:top_k]:
        candidate = Candidate.objects.get(pk=result["candidate_id"])
        evidence = result["evidence"]
        matched_skills = _merge_skills(result["matched_skills"], candidate.skill_tags or [], required_skills)
        missing_skills = _missing_skills(required_skills, matched_skills)

        scores = {
            "semantic_score": round(float(result["semantic_score"]), 4),
            "skill_match_score": round(_skill_score(required_skills, matched_skills), 4),
            "experience_score": round(_experience_score(candidate.years_experience, job.min_years_experience), 4),
            "interview_signal_score": round(_interview_signal_score(candidate, evidence, job), 4),
            "matched_skills": matched_skills,
        }
        final_score = round(
            scores["semantic_score"] * SEMANTIC_WEIGHT
            + scores["skill_match_score"] * SKILL_WEIGHT
            + scores["experience_score"] * EXPERIENCE_WEIGHT
            + scores["interview_signal_score"] * INTERVIEW_SIGNAL_WEIGHT,
            4,
        )
        scores["final_score"] = final_score

        explanation = generate_match_explanation_sync(
            candidate=candidate,
            job=job,
            scores=scores,
            evidence=evidence,
            missing_skills=missing_skills,
        )
        questions = generate_interview_questions_sync(
            candidate=candidate,
            job=job,
            focus_areas=missing_skills or required_skills,
            question_count=5,
        )

        match, _ = CandidateMatch.objects.update_or_create(
            job=job,
            candidate=candidate,
            defaults={
                "semantic_score": scores["semantic_score"],
                "skill_match_score": scores["skill_match_score"],
                "experience_score": scores["experience_score"],
                "interview_signal_score": scores["interview_signal_score"],
                "final_score": final_score,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "evidence": evidence,
                "explanation": explanation,
                "interview_questions": questions,
            },
        )
        saved_matches.append(match.id)

    return {"job_id": job.id, "matches": saved_matches, "count": len(saved_matches)}


def _job_query(job: Job) -> str:
    skills = ", ".join([*(job.required_skills or []), *(job.preferred_skills or [])])
    leadership = "leadership experience required" if job.leadership_required else ""
    return "\n".join([job.title, job.description, skills, leadership]).strip()


def _merge_skills(search_hits: list[str], candidate_skills: list[str], required_skills: list[str]) -> list[str]:
    normalized_required = {normalize_skill(skill): skill for skill in required_skills}
    normalized_hits = {normalize_skill(skill) for skill in [*search_hits, *candidate_skills]}
    matched = [label for key, label in normalized_required.items() if key in normalized_hits]
    return sorted(set(matched), key=str.lower)


def _missing_skills(required_skills: list[str], matched_skills: list[str]) -> list[str]:
    matched = {normalize_skill(skill) for skill in matched_skills}
    return [skill for skill in required_skills if normalize_skill(skill) not in matched]


def _skill_score(required_skills: list[str], matched_skills: list[str]) -> float:
    if not required_skills:
        return 1.0
    return min(1.0, len(matched_skills) / len(required_skills))


def _experience_score(candidate_years: Decimal, required_years: Decimal) -> float:
    required = float(required_years or 0)
    if required <= 0:
        return 1.0
    return min(1.0, float(candidate_years or 0) / required)


def _interview_signal_score(candidate: Candidate, evidence: list[str], job: Job) -> float:
    if not job.leadership_required:
        return 1.0
    combined = "\n".join([*(candidate.leadership_signals or []), *evidence])
    return 1.0 if extract_leadership_signals(combined) else 0.0

