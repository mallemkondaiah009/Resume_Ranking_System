from django.contrib import admin

from .models import Candidate


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ["id", "display_name", "current_title", "years_experience", "created_at"]
    search_fields = ["first_name", "last_name", "email", "current_title", "skill_tags"]
    list_filter = ["created_at"]
    readonly_fields = ["created_at", "updated_at"]

