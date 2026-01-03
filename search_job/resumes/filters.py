import django_filters
from .models import Resume


class ResumeFilter(django_filters.FilterSet):
    salary_min = django_filters.NumberFilter(
        field_name="salary_expectation", lookup_expr="gte"
    )
    salary_max = django_filters.NumberFilter(
        field_name="salary_expectation", lookup_expr="lte"
    )
    created_at = django_filters.DateFilter(field_name="created_at", lookup_expr="date")

    class Meta:
        model = Resume
        fields = ["is_public"]
