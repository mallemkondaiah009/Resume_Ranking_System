from django.db import models
from pgvector.django import VectorField

from apps.candidates.models import Candidate


class CandidateDocument(models.Model):
    class DocumentType(models.TextChoices):
        RESUME = "resume", "Resume"
        INTERVIEW_NOTE = "interview_note", "Interview note"

    class ProcessingStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        PROCESSED = "processed", "Processed"
        FAILED = "failed", "Failed"

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=40, choices=DocumentType.choices)
    file = models.FileField(upload_to="candidate_documents/", blank=True, null=True)
    original_filename = models.CharField(max_length=255, blank=True)
    mime_type = models.CharField(max_length=120, blank=True)
    raw_text = models.TextField(blank=True)
    sanitized_text = models.TextField(blank=True)
    extracted_profile = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=ProcessingStatus.choices, default=ProcessingStatus.PENDING)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["candidate", "document_type"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_document_type_display()} for {self.candidate}"


class DocumentChunk(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="chunks")
    document = models.ForeignKey(CandidateDocument, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.PositiveIntegerField()
    text = models.TextField()
    sanitized_text = models.TextField()
    embedding = VectorField(dimensions=384, null=True, blank=True)
    embedding_model = models.CharField(max_length=180, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_id", "chunk_index"]
        unique_together = [("document", "chunk_index")]
        indexes = [
            models.Index(fields=["candidate", "document"]),
            models.Index(fields=["embedding_model"]),
        ]

    def __str__(self) -> str:
        return f"Chunk {self.chunk_index} / document {self.document_id}"

