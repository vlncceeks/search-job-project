from import_export import resources, fields
from .models import Resume


class ResumeResource(resources.ModelResource):
    user_email = fields.Field(column_name="Email пользователя")
    skills = fields.Field(column_name="Навыки")

    class Meta:
        model = Resume
        fields = (
            "id",
            "user_email",
            "desired_position",
            "skills",
            "salary_expectation",
            "is_public",
            "created_at",
        )

    def dehydrate_salary_expectation(self, resume):
        """
        Форматирование зарплаты
        """
        return f"{resume.salary_expectation} ₽"

    def dehydrate_user_email(self, resume):
        return resume.user.email if resume.user else "-"

    def dehydrate_skills(self, resume):
        """
        Экспорт навыков
        """
        return ", ".join(
            resume.resume_skills.select_related("skill").values_list(
                "skill__name", flat=True
            )
        )
