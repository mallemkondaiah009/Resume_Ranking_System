from pathlib import Path

from django.conf import settings
from django.db import transaction

from apps.candidates.models import Candidate
from apps.rag.bias import sanitize_text_for_ranking
from apps.rag.embeddings import embed_documents
from apps.rag.llm import generate_candidate_profile_sync

from .chunkers import chunk_text, normalize_text
from .models import CandidateDocument, DocumentChunk
from .parsers import extract_text_from_file


def create_candidate_for_upload(uploaded_filename: str) -> Candidate:
    stem = Path(uploaded_filename).stem.replace("_", " ").replace("-", " ").strip()
    first_name = stem[:120] if stem else "Uploaded candidate"
    return Candidate.objects.create(first_name=first_name, source_filename=uploaded_filename)


def create_uploaded_document(
    *,
    uploaded_file,
    document_type: str,
    candidate_id: int | None = None,
) -> CandidateDocument:
    candidate = Candidate.objects.get(pk=candidate_id) if candidate_id else create_candidate_for_upload(uploaded_file.name)
    return CandidateDocument.objects.create(
        candidate=candidate,
        document_type=document_type,
        file=uploaded_file,
        original_filename=uploaded_file.name,
        mime_type=getattr(uploaded_file, "content_type", "") or "",
    )


def create_interview_note(*, candidate_id: int, note: str, metadata: dict | None = None) -> CandidateDocument:
    candidate = Candidate.objects.get(pk=candidate_id)
    return CandidateDocument.objects.create(
        candidate=candidate,
        document_type=CandidateDocument.DocumentType.INTERVIEW_NOTE,
        raw_text=normalize_text(note),
        original_filename="interview-note.txt",
        mime_type="text/plain",
        metadata=metadata or {},
    )


def process_document(*, document_id: int, task_id: str | None = None) -> dict:
    document = CandidateDocument.objects.select_related("candidate").get(pk=document_id)
    document.status = CandidateDocument.ProcessingStatus.PROCESSING
    document.error_message = ""
    document.metadata = {**document.metadata, "celery_task_id": task_id} if task_id else document.metadata
    document.save(update_fields=["status", "error_message", "metadata", "updated_at"])

    try:
        raw_text = _load_document_text(document)
        sanitized_text = sanitize_text_for_ranking(raw_text, candidate=document.candidate)
        profile = {}
        if document.document_type == CandidateDocument.DocumentType.RESUME:
            profile = generate_candidate_profile_sync(raw_text)
            _apply_profile_to_candidate(document.candidate, profile, document.original_filename)

        chunks = chunk_text(raw_text)
        sanitized_chunks = [sanitize_text_for_ranking(chunk, candidate=document.candidate) for chunk in chunks]
        embeddings = embed_documents(sanitized_chunks) if sanitized_chunks else []

        with transaction.atomic():
            document.raw_text = raw_text
            document.sanitized_text = sanitized_text
            document.extracted_profile = profile
            document.status = CandidateDocument.ProcessingStatus.PROCESSED
            document.error_message = ""
            document.save(
                update_fields=[
                    "raw_text",
                    "sanitized_text",
                    "extracted_profile",
                    "status",
                    "error_message",
                    "updated_at",
                ]
            )

            DocumentChunk.objects.filter(document=document).delete()
            DocumentChunk.objects.bulk_create(
                [
                    DocumentChunk(
                        candidate=document.candidate,
                        document=document,
                        chunk_index=index,
                        text=chunk,
                        sanitized_text=sanitized_chunks[index],
                        embedding=embeddings[index],
                        embedding_model=settings.EMBEDDING_MODEL,
                        metadata={
                            "document_type": document.document_type,
                            "source": document.original_filename,
                        },
                    )
                    for index, chunk in enumerate(chunks)
                ],
                batch_size=100,
            )

        return {"document_id": document.id, "candidate_id": document.candidate_id, "chunks": len(chunks)}
    except Exception as exc:
        document.status = CandidateDocument.ProcessingStatus.FAILED
        document.error_message = str(exc)
        document.save(update_fields=["status", "error_message", "updated_at"])
        raise


def _load_document_text(document: CandidateDocument) -> str:
    if document.raw_text and not document.file:
        return normalize_text(document.raw_text)
    if not document.file:
        return ""
    return normalize_text(extract_text_from_file(document.file.path))


def _apply_profile_to_candidate(candidate: Candidate, profile: dict, source_filename: str) -> None:
    candidate.first_name = profile.get("first_name", candidate.first_name) or candidate.first_name
    candidate.last_name = profile.get("last_name", candidate.last_name) or candidate.last_name
    candidate.email = profile.get("email", candidate.email) or candidate.email
    candidate.phone = profile.get("phone", candidate.phone) or candidate.phone
    candidate.current_title = profile.get("current_title", candidate.current_title) or candidate.current_title
    candidate.location = profile.get("location", candidate.location) or candidate.location
    candidate.profile_summary = profile.get("profile_summary", candidate.profile_summary) or candidate.profile_summary
    candidate.skill_tags = profile.get("skill_tags") or candidate.skill_tags
    candidate.leadership_signals = profile.get("leadership_signals") or candidate.leadership_signals
    candidate.source_filename = source_filename or candidate.source_filename

    years = profile.get("years_experience")
    if years is not None:
        try:
            candidate.years_experience = years
        except (TypeError, ValueError):
            pass

    candidate.save(
        update_fields=[
            "first_name",
            "last_name",
            "email",
            "phone",
            "current_title",
            "location",
            "profile_summary",
            "skill_tags",
            "leadership_signals",
            "source_filename",
            "years_experience",
            "updated_at",
        ]
    )

