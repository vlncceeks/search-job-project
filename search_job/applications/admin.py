from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("vacancy", "resume", "status", "created_at")
    list_filter = ("status",)
    search_fields = (
        "vacancy__title",
        "resume__desired_position",
    )
    autocomplete_fields = ("vacancy", "resume")
    ordering = ("-created_at",)
