from django.shortcuts import render

from .models import Vacancy

# Create your views here.


def index(request):
    num_vacancies = Vacancy.objects.all().count()
    num_active_vacancies = Vacancy.objects.filter(status__exact="active").count()
    return render(
        request,
        "index.html",
        context={
            "num_vacancies": num_vacancies,
            "num_active_vacancies": num_active_vacancies,
        },
    )
