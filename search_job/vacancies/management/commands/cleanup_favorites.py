from django.core.management.base import BaseCommand
from vacancies.models import FavoriteVacancy


class Command(BaseCommand):
    help = "Удаляет избранные вакансии по статусу"

    def add_arguments(self, parser):
        parser.add_argument(
            "--statuses",
            nargs="+",
            type=str,
            help="Список статусов вакансий для удаления",
        )

    def handle(self, *args, **options):
        statuses = options.get("statuses")

        qs = FavoriteVacancy.objects.all()

        if statuses:
            qs = qs.filter(vacancy__status__in=statuses)
        else:
            qs = qs.exclude(vacancy__status="active")

        deleted, _ = qs.delete()

        self.stdout.write(self.style.SUCCESS(f"Удалено записей: {deleted}"))
