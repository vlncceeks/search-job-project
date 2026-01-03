from django.db import models
from django.conf import settings  # для связи с пользователями
from simple_history.models import HistoricalRecords


class City(models.Model):
    """Модель городов"""

    name = models.CharField(max_length=100, verbose_name="Название города", unique=True)

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Города"
        ordering = ["name"]

    def __str__(self):
        return self.name


class FavoriteVacancy(models.Model):
    history = HistoricalRecords()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorite_vacancies",
    )
    vacancy = models.ForeignKey(
        "vacancies.Vacancy", on_delete=models.CASCADE, related_name="favorited_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "vacancy")
        verbose_name = "Избранная вакансия"
        verbose_name_plural = "Избранные вакансии"

    def __str__(self):
        return f"{self.user}  {self.vacancy}"


class Vacancy(models.Model):
    history = HistoricalRecords()

    # Статусы вакансии
    STATUS_CHOICES = [
        ("draft", "Черновик"),
        ("active", "Активная"),
        ("paused", "Приостановлена"),
        ("closed", "Закрыта"),
        ("archived", "В архиве"),
    ]

    # Опыт работы
    EXPERIENCE_CHOICES = [
        ("no_matter", "Не имеет значения"),
        ("no_experience", "Нет опыта"),
        ("1_3_years", "От 1 года до 3 лет"),
        ("3_6_years", "От 3 до 6 лет"),
        ("more_6_years", "Более 6 лет"),
    ]

    # Тип занятости
    EMPLOYMENT_TYPE_CHOICES = [
        ("full-time", "Полная занятость"),
        ("part-time", "Частичная занятость"),
        ("contract", "Проектная работа"),
        ("volunteering", "Волонтерство"),
        ("internship", "Стажировка"),
    ]

    # Формат работы
    WORK_FORMAT_CHOICES = [
        ("office", "На месте работодателя"),
        ("travel", "Разъездной"),
        ("hybrid", "Гибрид"),
        ("remote", "Удалённо"),
    ]

    title = models.CharField(max_length=200, verbose_name="Название вакансии")
    description = models.TextField(verbose_name="Описание вакансии")

    salary_from = models.PositiveIntegerField(
        verbose_name="Зарплата от",
        null=True,
        blank=True,
        help_text="Минимальная зарплата",
    )
    salary_to = models.PositiveIntegerField(
        verbose_name="Зарплата до",
        null=True,
        blank=True,
        help_text="Максимальная зарплата",
    )

    experience = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default="no_matter",
        verbose_name="Опыт работы",
        help_text="Требуемый опыт работы для вакансии",
    )

    work_format = models.CharField(
        max_length=20,
        choices=WORK_FORMAT_CHOICES,
        default="office",
        verbose_name="Формат работы",
        help_text="Формат работы (офис, удалёнка и т.д.)",
    )

    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPE_CHOICES,
        default="full-time",
        verbose_name="Тип занятости",
    )

    # Связи с другими моделями
    industry = models.ForeignKey(
        "companies.Industry",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Отрасль/Индустрия",
        help_text="К какой отрасли относится вакансия",
        related_name="vacancies",
    )

    # Компания
    company = models.ForeignKey(
        "companies.Company",  # Ссылка на приложение companies
        on_delete=models.CASCADE,
        verbose_name="Компания",
        related_name="vacancies",
    )

    # Город
    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Город",
        related_name="vacancies",
    )

    # Статус и статистика
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
        verbose_name="Статус вакансии",
    )

    views_count = models.IntegerField(default=0, verbose_name="Количество просмотров")

    # Кто создал и даты
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Создатель вакансии",
        related_name="created_vacancies",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Вакансия"
        verbose_name_plural = "Вакансии"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["company", "created_at"]),
            models.Index(fields=["city", "created_at"]),
            models.Index(fields=["experience"]),
            models.Index(fields=["work_format"]),
            models.Index(fields=["employment_type"]),
            models.Index(fields=["industry"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.company.name})"

    def get_salary_display(self):
        """Форматированное отображение зарплаты"""
        if self.salary_from and self.salary_to:
            return f"{self.salary_from:,} - {self.salary_to:,} ₽".replace(",", " ")
        elif self.salary_from:
            return f"от {self.salary_from:,} ₽".replace(",", " ")
        elif self.salary_to:
            return f"до {self.salary_to:,} ₽".replace(",", " ")
        return "По договоренности"

    def increment_views(self):
        """Увеличить счетчик просмотров"""
        self.views_count += 1
        self.save(update_fields=["views_count"])

    def get_experience_display_short(self):
        """Короткое отображение опыта работы для карточек"""
        short_map = {
            "no_matter": "Любой опыт",
            "no_experience": "Без опыта",
            "1_3_years": "1-3 года",
            "3_6_years": "3-6 лет",
            "more_6_years": "6+ лет",
        }
        return short_map.get(self.experience, self.get_experience_display())

    def get_work_format_display_short(self):
        """Короткое отображение формата работы"""
        short_map = {
            "office": "Офис",
            "travel": "Разъезд",
            "hybrid": "Гибрид",
            "remote": "Удалёнка",
        }
        return short_map.get(self.work_format, self.get_work_format_display())

    def is_remote(self):
        """Проверка, является ли вакансия удалённой"""
        return self.work_format == "remote"

    def is_hybrid(self):
        """Проверка, является ли вакансия гибридной"""
        return self.work_format == "hybrid"
