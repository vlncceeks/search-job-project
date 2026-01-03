from rest_framework import serializers
from .models import Vacancy


class VacancySerializer(serializers.ModelSerializer):

    class Meta:
        model = Vacancy
        fields = [
            "id",
            "title",
            "description",
            "salary_from",
            "salary_to",
            "experience",
            "work_format",
            "employment_type",
            "industry",
            "company",
            "city",
            "status",
            "views_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "status",
            "views_count",
            "created_at",
            "updated_at",
        ]

    def validate_salary_from(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("salary_from должна быть больше 0")
        return value

    def validate(self, attrs):
        salary_from = attrs.get("salary_from")
        salary_to = attrs.get("salary_to")

        if salary_from and salary_to and salary_from > salary_to:
            raise serializers.ValidationError(
                "salary_from не может быть больше salary_to"
            )

        return attrs
