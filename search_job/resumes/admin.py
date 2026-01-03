from django.contrib import admin
from .models import Resume, ResumeSkill
from import_export.admin import ExportMixin
from .admin_resources import ResumeResource


class ResumeSkillInline(admin.TabularInline):
    model = ResumeSkill
    extra = 1
    autocomplete_fields = ("skill",)


@admin.register(Resume)
class ResumeAdmin(ExportMixin, admin.ModelAdmin):
    resource_class = ResumeResource
    list_display = ("desired_position", "user", "is_public", "created_at")
    list_filter = ("is_public",)
    search_fields = ("desired_position", "experience")
    autocomplete_fields = ("user",)
    inlines = (ResumeSkillInline,)

    def get_export_queryset(self, request):
        qs = super().get_export_queryset(request)
        return qs.filter(is_public=True)
