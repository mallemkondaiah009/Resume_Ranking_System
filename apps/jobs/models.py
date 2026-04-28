from django.db import models

from apps.candidates.models import Candidate


class Job(models.Model):
    class JobStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        CLOSED = "closed", "Closed"

    title = models.CharField(max_length=180)
    description = models.TextField()
    required_skills = models.JSONField(default=list, blank=True)
    preferred_skills = models.JSONField(default=list, blank=True)
    min_years_experience = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    leadership_required = models.BooleanField(default=False)
    bias_blind_mode = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=JobStatus.choices, default=JobStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self) -> str:
        return self.title


class CandidateMatch(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="matches")
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="job_matches")
    semantic_score = models.FloatField(default=0)
    skill_match_score = models.FloatField(default=0)
    experience_score = models.FloatField(default=0)
    interview_signal_score = models.FloatField(default=0)
    final_score = models.FloatField(default=0)
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    evidence = models.JSONField(default=list, blank=True)
    explanation = models.JSONField(default=dict, blank=True)
    interview_questions = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-final_score", "-updated_at"]
        unique_together = [("job", "candidate")]
        indexes = [
            models.Index(fields=["job", "final_score"]),
        ]

    def __str__(self) -> str:
        return f"{self.candidate} -> {self.job} ({self.final_score:.2f})"

