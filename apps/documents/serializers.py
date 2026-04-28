from django.conf import settings
from rest_framework import serializers

from apps.candidates.models import Candidate

from .models import CandidateDocument, DocumentChunk


class CandidateDocumentSerializer(serializers.ModelSerializer):
    candidate_label = serializers.CharField(source="candidate.display_name", read_only=True)

    class Meta:
        model = CandidateDocument
        fields = [
            "id",
            "candidate",
            "candidate_label",
            "document_type",
            "original_filename",
            "mime_type",
            "status",
            "error_message",
            "extracted_profile",
            "metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "candidate_label",
            "status",
            "error_message",
            "extracted_profile",
            "metadata",
            "created_at",
            "updated_at",
        ]


class DocumentChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentChunk
        fields = [
            "id",
            "candidate",
            "document",
            "chunk_index",
            "sanitized_text",
            "metadata",
            "created_at",
        ]
        read_only_fields = fields


class DocumentUploadSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField(required=False)
    document_type = serializers.ChoiceField(
        choices=CandidateDocument.DocumentType.choices,
        default=CandidateDocument.DocumentType.RESUME,
    )
    file = serializers.FileField()

    def validate_file(self, uploaded_file):
        if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
            raise serializers.ValidationError("File is larger than the configured upload limit.")
        extension = uploaded_file.name.rsplit(".", 1)[-1].lower()
        if extension not in {"pdf", "docx", "txt"}:
            raise serializers.ValidationError("Only PDF, DOCX, and TXT files are supported.")
        return uploaded_file

    def validate_candidate_id(self, candidate_id: int):
        if not Candidate.objects.filter(pk=candidate_id).exists():
            raise serializers.ValidationError("Candidate does not exist.")
        return candidate_id


class InterviewNoteSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField()
    note = serializers.CharField(max_length=50000)
    metadata = serializers.JSONField(required=False, default=dict)

    def validate_candidate_id(self, candidate_id: int):
        if not Candidate.objects.filter(pk=candidate_id).exists():
            raise serializers.ValidationError("Candidate does not exist.")
        return candidate_id

