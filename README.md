# HR Resume and Candidate Matching System

Async Django/ADRF RAG app for matching job descriptions with resumes and interview notes.

## Features

- Resume upload for PDF, DOCX, and TXT
- Interview note ingestion
- Resume parsing and candidate profile extraction
- HuggingFace sentence-transformer embeddings
- PostgreSQL + pgvector semantic search
- Job-to-candidate scoring
- Groq-backed match explanations
- Groq-backed interview question generation
- Bias-blind ranking using sanitized text and identity-field removal
- Redis + Celery background processing

## Stack

- Django 5 + Django REST Framework + ADRF
- Celery with Redis broker/result backend
- PostgreSQL 16 with pgvector
- LangChain for text splitting, HuggingFace embeddings, and Groq chat calls
- Docker Compose for `db`, `redis`, `web`, and `celery`

## Run Locally

```bash
docker compose up --build
```

The API runs at:

```text
http://localhost:8000/api/
```

Optional Groq setup:

```bash
set GROQ_API_KEY=your_key_here
```

Without `GROQ_API_KEY`, the app still works with deterministic fallback extraction, explanations, and interview questions. The first embedding run downloads the HuggingFace model inside the container.

The first app image build can take a while because `sentence-transformers` installs the CPU ML stack used for local HuggingFace embeddings.

## Main Endpoints

```text
GET  /api/health/
GET  /api/tasks/{task_id}/

GET  /api/candidates/
POST /api/candidates/
POST /api/candidates/search/
POST /api/candidates/{id}/interview-questions/

GET  /api/documents/
POST /api/documents/upload/
POST /api/documents/interview-notes/
GET  /api/documents/{id}/

GET  /api/jobs/
POST /api/jobs/
POST /api/jobs/{id}/match-candidates/
GET  /api/jobs/{id}/matches/
```

## Example Flow

Upload a resume:

```bash
curl -X POST http://localhost:8000/api/documents/upload/ \
  -F "document_type=resume" \
  -F "file=@Mallem_Kondaiah_Resume.pdf"
```

Create a job:

```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Senior Django Engineer\",\"description\":\"Build APIs and lead delivery on AWS.\",\"required_skills\":[\"Django\",\"AWS\",\"leadership\"],\"min_years_experience\":5,\"leadership_required\":true}"
```

Start matching:

```bash
curl -X POST http://localhost:8000/api/jobs/1/match-candidates/ \
  -H "Content-Type: application/json" \
  -d "{\"top_k\":10}"
```

Search candidates directly:

```bash
curl -X POST http://localhost:8000/api/candidates/search/ \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"Django AWS leadership experience\",\"required_skills\":[\"Django\",\"AWS\",\"leadership\"],\"top_k\":10,\"bias_blind\":true}"
```

## Scoring

Candidate ranking uses deterministic scoring:

```text
final_score =
  semantic_similarity * 0.45
+ skill_match_score * 0.30
+ experience_score * 0.15
+ interview_signal_score * 0.10
```

Groq is used for explanations and questions, not as the only ranking authority.

## Bias Control

The system stores raw text for auditability but embeds and ranks against sanitized text. The sanitizer removes or suppresses:

- email and phone
- candidate name where known
- age/date of birth
- gender/sex
- marital status
- nationality/citizenship
- religion/race/ethnicity/caste
- address/photo/headshot lines
