CANDIDATE_PROFILE_EXTRACTION_PROMPT = """
Extract a candidate profile from the resume text.

Return only valid JSON with this shape:
{
  "first_name": "",
  "last_name": "",
  "email": "",
  "phone": "",
  "current_title": "",
  "years_experience": 0,
  "location": "",
  "profile_summary": "",
  "skill_tags": [],
  "leadership_signals": []
}

Resume text:
{resume_text}
"""

MATCH_EXPLANATION_PROMPT = """
You are helping a recruiter evaluate a candidate against a job.

Use only the provided job-relevant evidence. Do not infer protected attributes.

Job:
{job_text}

Candidate:
{candidate_text}

Scores:
{scores}

Evidence:
{evidence}

Missing skills:
{missing_skills}

Return a concise JSON object:
{
  "summary": "",
  "strengths": [],
  "gaps": [],
  "evidence": []
}
"""

INTERVIEW_QUESTIONS_PROMPT = """
Generate targeted interview questions for a recruiter.

Candidate context:
{candidate_context}

Job context:
{job_context}

Focus areas:
{focus_areas}

Return only a JSON array of {count} questions. Each item must have:
{
  "question": "",
  "reason": "",
  "target_signal": ""
}
"""

