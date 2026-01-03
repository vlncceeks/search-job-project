from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from rest_framework.filters import SearchFilter

from .models import Resume, ResumeSkill
from .serializers import ResumeSerializer
from .permissions import IsCandidateOrReadOnly
from .filters import ResumeFilter


class ResumeViewSet(ModelViewSet):
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated, IsCandidateOrReadOnly]

    filter_backends = [DjangoFilterBackend, SearchFilter]

    # Поиск по тексту
    search_fields = ["desired_position", "education", "experience"]

    filterset_class = ResumeFilter

    def get_queryset(self):
        user = self.request.user
        qs = Resume.objects.all()

        if user.is_superuser or user.role == "admin":
            qs = qs

        elif user.role == "employer":
            qs = qs.filter(is_public=True)

        else:
            qs = qs.filter(user=user)

        position = self.request.query_params.get("position")
        if position:
            qs = qs.filter(desired_position__icontains=position)

        return qs

    def perform_create(self, serializer):
        resume = serializer.save(user=self.request.user)

        skills = self.request.data.get("skills", [])
        for skill_id in skills:
            ResumeSkill.objects.create(resume=resume, skill_id=skill_id)

    @action(methods=["GET"], detail=False)
    def my(self, request):
        resumes = Resume.objects.filter(user=request.user)
        serializer = self.get_serializer(resumes, many=True)
        return Response(serializer.data)

    @action(methods=["POST"], detail=True)
    def publish(self, request, pk=None):
        resume = self.get_object()

        if request.user != resume.user:
            return Response(
                {"detail": "Это не Ваше резюме"}, status=status.HTTP_403_FORBIDDEN
            )

        resume.is_public = True
        resume.save()

        return Response({"status": "the resume is published"})

    @action(methods=["POST"], detail=True)
    def hide(self, request, pk=None):
        resume = self.get_object()

        if request.user != resume.user:
            return Response(
                {"detail": "Это не Ваше резюме"}, status=status.HTTP_403_FORBIDDEN
            )

        resume.is_public = False
        resume.save()

        return Response({"status": "the resume is hidden"})
