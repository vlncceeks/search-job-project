from django import forms
from .models import Resume
from skills.models import Skill


class ResumePhotoForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["photo_image"]


class ResumeForm(forms.ModelForm):
    skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        widget=forms.SelectMultiple(attrs={"class": "form-control select2"}),
        required=False,
        label="Навыки",
    )

    class Meta:
        model = Resume
        fields = [
            "desired_position",
            "experience",
            "education",
            "salary_expectation",
            "photo_image",
        ]
        labels = {
            "education": "Профильное образование",
        }
