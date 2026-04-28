from rest_framework import serializers

from apps.candidates.serializers import CandidateSerializer

from .models import CandidateMatch, Job


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "description",
            "required_skills",
            "preferred_skills",
            "min_years_experience",
            "leadership_required",
            "bias_blind_mode",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class CandidateMatchSerializer(serializers.ModelSerializer):
    candidate = CandidateSerializer(read_only=True)

    class Meta:
        model = CandidateMatch
        fields = [
            "id",
            "job",
            "candidate",
            "semantic_score",
            "skill_match_score",
            "experience_score",
            "interview_signal_score",
            "final_score",
            "matched_skills",
            "missing_skills",
            "evidence",
            "explanation",
            "interview_questions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class MatchCandidatesRequestSerializer(serializers.Serializer):
    top_k = serializers.IntegerField(min_value=1, max_value=50, default=10)

