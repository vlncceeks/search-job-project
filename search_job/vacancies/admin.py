from django.contrib import admin
from .models import City, Vacancy, FavoriteVacancy


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "city",
        "status",
        "experience",
        "work_format",
        "employment_type",
        "created_at",
    )
    list_filter = (
        "status",
        "experience",
        "work_format",
        "employment_type",
        "city",
        "company",
    )
    search_fields = ("title", "description")
    ordering = ("-created_at",)
    autocomplete_fields = ("company", "city", "industry", "created_by")
    readonly_fields = ("views_count", "created_at", "updated_at")


@admin.register(FavoriteVacancy)
class FavoriteVacancyAdmin(admin.ModelAdmin):
    list_display = ("user", "vacancy", "created_at")
    search_fields = ("user__email", "vacancy__title")
    autocomplete_fields = ("user", "vacancy")
