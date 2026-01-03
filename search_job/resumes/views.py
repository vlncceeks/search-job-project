from django.shortcuts import render, redirect, get_object_or_404
from .models import Resume, ResumeSkill
from .forms import ResumePhotoForm, ResumeForm
from django.contrib.auth.decorators import login_required

# Create your views here.


def all_resumes_view(request):
    resumes = Resume.objects.filter(is_public=True)
    return render(request, "resumes.html", {"resumes": resumes})


def resume_by_id_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, is_public=True)
    return render(
        request, "resume_detail.html", {"resume": resume, "user": request.user}
    )


def create_resume_view(request):
    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            skills = form.cleaned_data["skills"]
            for skill in skills:
                ResumeSkill.objects.create(resume=resume, skill=skill)

            return redirect("resumes:resume_detail", resume.id)
    else:
        form = ResumeForm()
    return render(
        request, "resume_form.html", {"form": form, "title": "Создание резюме"}
    )


@login_required
def resume_edit_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)

    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES, instance=resume)
        if form.is_valid():
            resume = form.save()

            ResumeSkill.objects.filter(resume=resume).delete()
            for skill in form.cleaned_data["skills"]:
                ResumeSkill.objects.create(resume=resume, skill=skill)

            return redirect("resumes:resume_detail", resume.id)
    else:
        form = ResumeForm(
            instance=resume,
            initial={"skills": resume.resume_skills.values_list("skill", flat=True)},
        )

    return render(
        request, "resume_form.html", {"form": form, "title": "Редактирование резюме"}
    )


@login_required
def resume_delete_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    resume.delete()
    return redirect("users:profile")
