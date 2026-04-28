from rest_framework import serializers

from .models import Candidate


class CandidateSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(read_only=True)
    bias_blind_label = serializers.CharField(read_only=True)

    class Meta:
        model = Candidate
        fields = [
            "id",
            "display_name",
            "bias_blind_label",
            "first_name",
            "last_name",
            "email",
            "phone",
            "current_title",
            "years_experience",
            "location",
            "profile_summary",
            "skill_tags",
            "leadership_signals",
            "source_filename",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "display_name", "bias_blind_label", "created_at", "updated_at"]


class CandidateSearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=2000)
    top_k = serializers.IntegerField(min_value=1, max_value=50, default=10)
    required_skills = serializers.ListField(
        child=serializers.CharField(max_length=80),
        required=False,
        default=list,
    )
    bias_blind = serializers.BooleanField(default=True)


class InterviewQuestionRequestSerializer(serializers.Serializer):
    job_id = serializers.IntegerField(required=False)
    focus_areas = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        default=list,
    )
    question_count = serializers.IntegerField(min_value=1, max_value=12, default=6)

