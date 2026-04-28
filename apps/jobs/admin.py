from django.contrib import admin

from .models import CandidateMatch, Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "status", "min_years_experience", "leadership_required", "bias_blind_mode", "created_at"]
    list_filter = ["status", "leadership_required", "bias_blind_mode", "created_at"]
    search_fields = ["title", "description", "required_skills", "preferred_skills"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(CandidateMatch)
class CandidateMatchAdmin(admin.ModelAdmin):
    list_display = ["id", "job", "candidate", "final_score", "semantic_score", "skill_match_score", "updated_at"]
    list_filter = ["job", "created_at", "updated_at"]
    search_fields = ["job__title", "candidate__first_name", "candidate__last_name", "candidate__email"]
    list_select_related = ["job", "candidate"]
    readonly_fields = ["created_at", "updated_at"]

