from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Candidate",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(blank=True, max_length=120)),
                ("last_name", models.CharField(blank=True, max_length=120)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("phone", models.CharField(blank=True, max_length=40)),
                ("current_title", models.CharField(blank=True, max_length=180)),
                ("years_experience", models.DecimalField(decimal_places=1, default=0, max_digits=4)),
                ("location", models.CharField(blank=True, max_length=180)),
                ("profile_summary", models.TextField(blank=True)),
                ("skill_tags", models.JSONField(blank=True, default=list)),
                ("leadership_signals", models.JSONField(blank=True, default=list)),
                ("source_filename", models.CharField(blank=True, max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="candidate",
            index=models.Index(fields=["email"], name="cand_email_idx"),
        ),
        migrations.AddIndex(
            model_name="candidate",
            index=models.Index(fields=["created_at"], name="cand_created_idx"),
        ),
    ]
