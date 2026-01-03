from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from .models import Vacancy, FavoriteVacancy
from .serializers import VacancySerializer
from .permissions import IsEmployerOrReadOnly


class VacancyViewSet(ModelViewSet):
    serializer_class = VacancySerializer
    permission_classes = [
        IsAuthenticated,
        IsEmployerOrReadOnly,
    ]

    def get_queryset(self):
        user = self.request.user
        qs = Vacancy.objects.all()

        if user.is_superuser or user.role == "admin":
            qs = qs

        elif user.role == "employer":
            qs = qs.filter(Q(created_by=user) | Q(status="active"))

        else:
            qs = qs.filter(status="active")

        search = self.request.query_params.get("q")
        if search:
            qs = qs.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, status="draft")

    def retrieve(self, request, *args, **kwargs):
        vacancy = self.get_object()

        if request.user.role != "employer":
            vacancy.increment_views()

        serializer = self.get_serializer(vacancy)
        return Response(serializer.data)

    def get_permissions(self):
        if self.action == "favorite":
            return [IsAuthenticated()]

        if self.action in ["update", "partial_update", "destroy"]:
            return [IsEmployerOrReadOnly()]

        return super().get_permissions()

    @action(methods=["GET"], detail=False)
    def favorites(self, request):
        user = request.user

        vacancies = Vacancy.objects.filter(favorited_by__user=user).distinct()

        serializer = self.get_serializer(vacancies, many=True)
        return Response(serializer.data)

    @action(methods=["GET"], detail=False)
    def my(self, request):
        user = request.user

        vacancies = Vacancy.objects.filter(
            created_by=user,
        ).distinct()

        serializer = self.get_serializer(vacancies, many=True)
        return Response(serializer.data)

    @action(methods=["POST"], detail=True)
    def publish(self, request, pk=None):
        vacancy = self.get_object()

        if request.user != vacancy.created_by:
            return Response(
                {"detail": "Вы не владелец вакансии"}, status=status.HTTP_403_FORBIDDEN
            )

        vacancy.status = "active"
        vacancy.save(update_fields=["status"])

        return Response({"status": "vacancy published"})

    @action(methods=["POST"], detail=True)
    def pause(self, request, pk=None):
        vacancy = self.get_object()

        if request.user != vacancy.created_by:
            return Response(
                {"detail": "Вы не владелец вакансии"}, status=status.HTTP_403_FORBIDDEN
            )

        vacancy.status = "paused"
        vacancy.save(update_fields=["status"])

        return Response({"status": "vacancy paused"})

    @action(methods=["POST"], detail=True)
    def favorite(self, request, pk=None):
        vacancy = self.get_object()

        FavoriteVacancy.objects.get_or_create(user=request.user, vacancy=vacancy)

        return Response({"status": "added to favorites"})
