from django.db import models
from django.conf import settings
from simple_history.models import HistoricalRecords


"""Отрасль промышленности/сферы деятельности компании"""


class Industry(models.Model):
    name = models.CharField(
        max_length=200, verbose_name="Название отрасли", unique=True
    )
    description = models.TextField(verbose_name="Описание отрасли", blank=True)

    class Meta:
        verbose_name = "Отрасль"
        verbose_name_plural = "Отрасли"
        ordering = ["name"]

    def __str__(self):
        return self.name


"""Модель компании-работодателя"""


class Company(models.Model):
    history = HistoricalRecords()

    # Статусы верификации компании
    VERIFICATION_STATUS = [
        ("not_verified", "Не верифицирована"),
        ("pending", "На проверке"),
        ("verified", "Верифицирована"),
        ("rejected", "Отклонена"),
    ]

    # Основные поля
    name = models.CharField(
        max_length=200,
        verbose_name="Название компании",
        help_text="Полное официальное название компании",
    )

    short_name = models.CharField(
        max_length=100,
        verbose_name="Короткое название",
        blank=True,
        help_text="Сокращенное или торговое название",
    )

    description = models.TextField(
        verbose_name="Описание компании",
        help_text="Чем занимается компания, миссия, ценности",
    )

    # Контактная информация
    website = models.URLField(verbose_name="Веб-сайт", max_length=200, blank=True)

    email = models.EmailField(verbose_name="Контактный email", blank=True)

    phone = models.CharField(max_length=20, verbose_name="Телефон", blank=True)

    # Логотип и изображения
    logo_image = models.ImageField(
        verbose_name="Логотип компании",
        upload_to="companies/logos/",
        blank=True,
        null=True,
        help_text="Загрузите логотип компании",
    )

    # Связи
    industry = models.ForeignKey(
        Industry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Отрасль",
        related_name="companies",
    )

    # Верификация и статусы
    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="not_verified",
        verbose_name="Статус верификации",
    )

    is_active = models.BooleanField(default=True, verbose_name="Активна")

    # Работники компании (связь многие-ко-многим через отдельную таблицу)
    employees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="CompanyEmployee",
        related_name="companies_employed",
        verbose_name="Сотрудники компании",
        blank=True,
    )

    # Кто создал и управляет
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Создатель компании",
        related_name="created_companies",
    )

    # Статистика
    total_vacancies = models.IntegerField(default=0, verbose_name="Всего вакансий")

    active_vacancies = models.IntegerField(default=0, verbose_name="Активных вакансий")

    # Даты
    founded_year = models.IntegerField(
        verbose_name="Год основания",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Компания"
        verbose_name_plural = "Компании"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["verification_status", "is_active"]),
            models.Index(fields=["industry", "is_active"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.short_name})" if self.short_name else self.name

    def save(self, *args, **kwargs):

        if not self.short_name and self.name:
            self.short_name = self.name[:100]
        super().save(*args, **kwargs)

    def is_verified(self):
        return self.verification_status == "verified"

    is_verified.short_description = "Верифицирована"

    def update_vacancy_counters(self):
        from vacancies.models import Vacancy

        self.total_vacancies = Vacancy.objects.filter(company=self).count()
        self.active_vacancies = Vacancy.objects.filter(
            company=self, status="active"
        ).count()
        self.save(update_fields=["total_vacancies", "active_vacancies"])

    def get_active_vacancies(self):
        from vacancies.models import Vacancy

        return Vacancy.objects.filter(company=self, status="active")

    def get_employee_count(self):
        return self.employees.count()

    def get_display_name(self):
        return self.short_name or self.name


"""Промежуточная модель для связи компании и сотрудников с ролями"""


class CompanyEmployee(models.Model):
    history = HistoricalRecords()

    # Роли сотрудников в компании
    ROLE_CHOICES = [
        ("owner", "Владелец"),
        ("admin", "Администратор"),
        ("hr", "HR-менеджер"),
        ("recruiter", "Рекрутер"),
        ("viewer", "Наблюдатель"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        verbose_name="Компания",
        related_name="company_employees",
    )

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Сотрудник",
        related_name="employee_companies",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="recruiter",
        verbose_name="Роль в компании",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сотрудник компании"
        verbose_name_plural = "Сотрудники компаний"
        unique_together = [
            "company",
            "employee",
        ]  # Один пользователь - одна запись на компанию
        ordering = ["company", "role", "employee"]

    def __str__(self):
        return f"{self.employee} - {self.get_role_display()} в {self.company}"

    def is_owner_or_admin(self):
        return self.role in ["owner", "admin"]
