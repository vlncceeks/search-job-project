from django.contrib import admin
from .models import Industry, Company, CompanyEmployee


class CompanyEmployeeInline(admin.TabularInline):
    model = CompanyEmployee
    extra = 1
    autocomplete_fields = ("employee",)


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "verification_status",
        "is_active",
        "industry",
        "created_at",
    )
    list_filter = ("verification_status", "is_active", "industry")
    search_fields = ("name", "short_name", "description")
    autocomplete_fields = ("industry", "created_by")
    inlines = (CompanyEmployeeInline,)
    readonly_fields = (
        "total_vacancies",
        "active_vacancies",
        "created_at",
        "updated_at",
    )
