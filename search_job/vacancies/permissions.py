from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsEmployerOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        # Создание / изменение — только работодатель или админ
        return request.user.is_authenticated and (
            request.user.role == "employer" or request.user.is_superuser
        )

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        # Админ может всё
        if request.user.is_superuser:
            return True

        # Изменять может только создатель вакансии
        return obj.created_by == request.user
