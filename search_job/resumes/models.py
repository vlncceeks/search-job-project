from django.db import models
from django.conf import settings
from simple_history.models import HistoricalRecords


class Resume(models.Model):
    history = HistoricalRecords()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resumes"
    )

    desired_position = models.CharField(max_length=200)
    experience = models.TextField()
    education = models.TextField()

    salary_expectation = models.PositiveIntegerField(null=True, blank=True)

    photo_image = models.ImageField(upload_to="resumes/photos/", blank=True, null=True)

    is_public = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Резюме"
        verbose_name_plural = "Резюме"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.desired_position} — {self.user}"


class ResumeSkill(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="resume_skills",
        verbose_name="Резюме",
    )
    skill = models.ForeignKey(
        "skills.Skill",
        on_delete=models.CASCADE,
        related_name="skill_resumes",
        verbose_name="Навыки",
    )

    class Meta:
        verbose_name = "Резюме - навыки"
        verbose_name_plural = "Резюме - навыки"
        unique_together = ("resume", "skill")
