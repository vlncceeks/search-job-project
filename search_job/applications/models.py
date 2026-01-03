from django.db import models
from simple_history.models import HistoricalRecords


class Application(models.Model):
    history = HistoricalRecords()
    STATUS_CHOICES = [
        ("sent", "Отправлен"),
        ("viewed", "Просмотрен"),
        ("invited", "Приглашён"),
        ("rejected", "Отклонён"),
        ("accepted", "Принят"),
    ]

    vacancy = models.ForeignKey(
        "vacancies.Vacancy", on_delete=models.CASCADE, related_name="applications"
    )

    resume = models.ForeignKey(
        "resumes.Resume", on_delete=models.CASCADE, related_name="applications"
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="sent")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Отклик"
        verbose_name_plural = "Отклики"
        unique_together = ("vacancy", "resume")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.resume} → {self.vacancy}"
