from django.db import models


class Candidate(models.Model):
    first_name = models.CharField(max_length=120, blank=True)
    last_name = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    current_title = models.CharField(max_length=180, blank=True)
    years_experience = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    location = models.CharField(max_length=180, blank=True)
    profile_summary = models.TextField(blank=True)
    skill_tags = models.JSONField(default=list, blank=True)
    leadership_signals = models.JSONField(default=list, blank=True)
    source_filename = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self) -> str:
        return self.display_name

    @property
    def display_name(self) -> str:
        name = " ".join(part for part in [self.first_name, self.last_name] if part).strip()
        return name or self.email or f"Candidate #{self.pk}"

    @property
    def bias_blind_label(self) -> str:
        return f"Candidate #{self.pk}"

