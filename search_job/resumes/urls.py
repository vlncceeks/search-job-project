from django.urls import path
from . import views

app_name = "resumes"

urlpatterns = [
    path("", views.all_resumes_view, name="resumes"),
    path("create/", views.create_resume_view, name="resume_create"),
    path("<int:resume_id>/", views.resume_by_id_view, name="resume_detail"),
    path("<int:resume_id>/edit/", views.resume_edit_view, name="resume_edit"),
    path("<int:resume_id>/delete/", views.resume_delete_view, name="resume_delete"),
]
