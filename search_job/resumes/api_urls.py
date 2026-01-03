from rest_framework.routers import DefaultRouter
from .api_views import ResumeViewSet

router = DefaultRouter()
router.register(r"resumes", ResumeViewSet, basename="resume")

urlpatterns = router.urls
