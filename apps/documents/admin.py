from django.contrib import admin

from .models import CandidateDocument, DocumentChunk


@admin.register(CandidateDocument)
class CandidateDocumentAdmin(admin.ModelAdmin):
    list_display = ["id", "candidate", "document_type", "status", "original_filename", "created_at"]
    list_filter = ["document_type", "status", "created_at"]
    search_fields = ["candidate__first_name", "candidate__last_name", "candidate__email", "original_filename", "raw_text"]
    readonly_fields = ["created_at", "updated_at"]
    list_select_related = ["candidate"]


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ["id", "candidate", "document", "chunk_index", "embedding_model", "created_at"]
    list_filter = ["embedding_model", "created_at"]
    search_fields = ["text", "sanitized_text", "candidate__first_name", "candidate__last_name"]
    list_select_related = ["candidate", "document"]

