from django.urls import path

from .views import (
    CandidateDetailView,
    CandidateInterviewQuestionView,
    CandidateListCreateView,
    CandidateSemanticSearchView,
)

urlpatterns = [
    path("", CandidateListCreateView.as_view(), name="candidate-list-create"),
    path("search/", CandidateSemanticSearchView.as_view(), name="candidate-semantic-search"),
    path("<int:pk>/", CandidateDetailView.as_view(), name="candidate-detail"),
    path("<int:pk>/interview-questions/", CandidateInterviewQuestionView.as_view(), name="candidate-interview-questions"),
]

