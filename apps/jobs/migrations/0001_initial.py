import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("candidates", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Job",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("description", models.TextField()),
                ("required_skills", models.JSONField(blank=True, default=list)),
                ("preferred_skills", models.JSONField(blank=True, default=list)),
                ("min_years_experience", models.DecimalField(decimal_places=1, default=0, max_digits=4)),
                ("leadership_required", models.BooleanField(default=False)),
                ("bias_blind_mode", models.BooleanField(default=True)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("active", "Active"), ("closed", "Closed")], default="active", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="CandidateMatch",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("semantic_score", models.FloatField(default=0)),
                ("skill_match_score", models.FloatField(default=0)),
                ("experience_score", models.FloatField(default=0)),
                ("interview_signal_score", models.FloatField(default=0)),
                ("final_score", models.FloatField(default=0)),
                ("matched_skills", models.JSONField(blank=True, default=list)),
                ("missing_skills", models.JSONField(blank=True, default=list)),
                ("evidence", models.JSONField(blank=True, default=list)),
                ("explanation", models.JSONField(blank=True, default=dict)),
                ("interview_questions", models.JSONField(blank=True, default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("candidate", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="job_matches", to="candidates.candidate")),
                ("job", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="matches", to="jobs.job")),
            ],
            options={
                "ordering": ["-final_score", "-updated_at"],
                "unique_together": {("job", "candidate")},
            },
        ),
        migrations.AddIndex(
            model_name="job",
            index=models.Index(fields=["status", "created_at"], name="job_status_created_idx"),
        ),
        migrations.AddIndex(
            model_name="candidatematch",
            index=models.Index(fields=["job", "final_score"], name="match_job_score_idx"),
        ),
    ]

