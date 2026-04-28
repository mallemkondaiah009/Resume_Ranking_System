from django.urls import path

from .views import JobDetailView, JobListCreateView, JobMatchCandidatesView, JobMatchesView

urlpatterns = [
    path("", JobListCreateView.as_view(), name="job-list-create"),
    path("<int:pk>/", JobDetailView.as_view(), name="job-detail"),
    path("<int:pk>/match-candidates/", JobMatchCandidatesView.as_view(), name="job-match-candidates"),
    path("<int:pk>/matches/", JobMatchesView.as_view(), name="job-matches"),
]

