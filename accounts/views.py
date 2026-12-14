from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import redirect, render

from jobs.models import Application, Job
from recruiters.models import Company
from students.models import StudentProfile
from tpo.models import log

from .forms import SignupForm


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    stats = {
        "jobs": Job.objects.filter(status="OPEN").count(),
        "companies": Company.objects.filter(approved=True).count(),
        "students": StudentProfile.objects.count(),
        "placed": Application.objects.filter(status="SELECTED").values("student").distinct().count(),
        "avg_ctc": Job.objects.filter(status__in=["OPEN", "CLOSED"]).aggregate(a=Avg("ctc_lpa"))["a"] or 0,
    }
    top = Company.objects.filter(approved=True).annotate(n=Count("jobs")).order_by("-n")[:6]
    return render(request, "home.html", {"stats": stats, "top": top})


def register(request, role):
    role = role.upper()
    if role not in ("STUDENT", "RECRUITER"):
        role = "STUDENT"
    form = SignupForm(request.POST or None, role=role)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        if role == "STUDENT":
            StudentProfile.objects.create(user=user)
        else:
            Company.objects.create(user=user, name=form.cleaned_data["company_name"])
        log(user, f"Registered as {role.lower()}")
        login(request, user)
        messages.success(request, "Account created. Complete your profile to get started.")
        return redirect("student_profile" if role == "STUDENT" else "company_profile")
    return render(request, "accounts/register.html", {"form": form, "role": role})


@login_required
def dashboard(request):
    """Send each role to its own home page."""
    role = "TPO" if request.user.is_superuser else request.user.role
    return redirect({"STUDENT": "student_home", "RECRUITER": "recruiter_home", "TPO": "tpo_home"}[role])
