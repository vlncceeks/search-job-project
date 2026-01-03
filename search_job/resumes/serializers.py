from rest_framework import serializers
from .models import Resume, ResumeSkill


class ResumeSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeSkill
        fields = ["skill"]


class ResumeSerializer(serializers.ModelSerializer):
    resume_skills = ResumeSkillSerializer(many=True, read_only=True)

    class Meta:
        model = Resume
        fields = [
            "id",
            "desired_position",
            "experience",
            "education",
            "salary_expectation",
            "photo_image",
            "is_public",
            "resume_skills",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        salary = attrs.get("salary_expectation")
        is_public = attrs.get("is_public")

        if salary <= 0:
            raise serializers.ValidationError("Ожидаемая зарплата должна быть больше 0")

        request = self.context.get("request")

        if is_public:
            skills = request.data.get("skills", [])
            if not skills:
                raise serializers.ValidationError(
                    "Нельзя публиковать резюме без указанных навыков"
                )

        return attrs
