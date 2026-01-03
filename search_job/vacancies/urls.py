from django.urls import path
from . import views

app_name = "vacancies"

urlpatterns = [
    path("", views.index, name="vacancies"),
]

from rest_framework.routers import DefaultRouter
from .api_views import VacancyViewSet

router = DefaultRouter()
router.register(r"vacancies", VacancyViewSet, basename="vacancies")

urlpatterns += router.urls
