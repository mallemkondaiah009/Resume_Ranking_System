from django.urls import path

from .views import DocumentDetailView, DocumentListView, DocumentUploadView, InterviewNoteCreateView

urlpatterns = [
    path("", DocumentListView.as_view(), name="document-list"),
    path("upload/", DocumentUploadView.as_view(), name="document-upload"),
    path("interview-notes/", InterviewNoteCreateView.as_view(), name="interview-note-create"),
    path("<int:pk>/", DocumentDetailView.as_view(), name="document-detail"),
]

