import csv

from django.contrib import messages
from django.db.models import Count, Q
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import role_required, to_int
from ai_engine import coach
from ai_engine.matcher import match
from jobs.models import Application, Job
from tpo.models import log

from .forms import CompanyForm, JobForm

RECRUITER = role_required("RECRUITER")


@RECRUITER
def home(request):
    c = request.user.company
    jobs = c.jobs.annotate(n=Count("applications"),
                           short=Count("applications", filter=Q(applications__status__in=["SHORTLISTED", "INTERVIEW"])),
                           sel=Count("applications", filter=Q(applications__status="SELECTED"))).order_by("-created")
    apps = Application.objects.filter(job__company=c)
    kpi = {"jobs": jobs.filter(status="OPEN").count(), "apps": apps.count(),
           "short": apps.filter(status__in=["SHORTLISTED", "INTERVIEW"]).count(),
           "hired": apps.filter(status="SELECTED").count()}
    latest = apps.select_related("student__user", "job").order_by("-applied_at")[:6]
    return render(request, "recruiters/home.html", {"c": c, "jobs": jobs, "kpi": kpi, "latest": latest})


@RECRUITER
def company(request):
    c = request.user.company
    form = CompanyForm(request.POST or None, instance=c)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company profile saved.")
        return redirect("recruiter_home")
    return render(request, "recruiters/company.html", {"form": form, "c": c})


@RECRUITER
def job_form(request, pk=None):
    c = request.user.company
    job = get_object_or_404(Job, pk=pk, company=c) if pk else None
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        j = form.save(commit=False)
        j.company = c
        j.status = "PENDING"  # every new or edited post is checked again by the TPO
        j.save()
        log(request.user, f"{'Edited' if pk else 'Posted'} job {j.title}")
        messages.success(request, "Job saved and sent to the TPO for approval.")
        return redirect("recruiter_home")
    return render(request, "recruiters/job_form.html", {"form": form, "job": job, "c": c})


@RECRUITER
@require_POST
def draft_jd(request):
    """AJAX: AI writes a draft description from title + skills."""
    title, skills = request.POST.get("title", "").strip(), request.POST.get("skills", "").strip()
    if not title:
        return JsonResponse({"error": "Enter a job title first"}, status=400)
    text, source = coach.write_jd(title[:120], skills[:300], request.user.company.name, request.POST.get("type", "Full-time"))
    log(request.user, f"AI drafted JD for {title} ({source})")
    return JsonResponse({"text": text, "source": source})


@RECRUITER
@require_POST
def close_job(request, pk):
    job = get_object_or_404(Job, pk=pk, company=request.user.company)
    if job.status == "OPEN":
        job.status = "CLOSED"
        job.save()
        log(request.user, f"Closed job {job.title}")
        messages.info(request, f"{job.title} closed for new applications.")
    else:
        messages.warning(request, f"{job.title} is not open, so there is nothing to close.")
    return redirect("recruiter_home")


@RECRUITER
def applicants(request, pk):
    job = get_object_or_404(Job, pk=pk, company=request.user.company)
    status = request.GET.get("status", "")
    apps = job.applications.select_related("student__user")
    if status in Application.Status.values:
        apps = apps.filter(status=status)
    else:
        status = ""
    if request.method == "POST":
        if "top" in request.POST:  # shortlist top-N by AI score
            n = max(1, min(50, to_int(request.POST.get("top"), 5)))
            ids = list(job.applications.filter(status="APPLIED").order_by("-score").values_list("id", flat=True)[:n])
            Application.objects.filter(id__in=ids).update(status="SHORTLISTED")
            log(request.user, f"Shortlisted top {len(ids)} for {job.title}")
            messages.success(request, f"Shortlisted {len(ids)} applicant(s) with the highest match scores.")
        else:
            app = get_object_or_404(Application, pk=to_int(request.POST.get("app"), 0), job=job)
            new = request.POST.get("status")
            if new in Application.Status.values and new != app.status:
                app.status = new
                app.save()
                log(request.user, f"{app.student} -> {new} for {job.title}")
                messages.success(request, f"{app.student} is now {app.get_status_display()}.")
        return redirect(request.get_full_path())
    rows = []
    for a in apps:
        live = match(a.student, job)  # live score in case the student updated the profile
        rows.append((a, live))
    rows.sort(key=lambda r: -r[1]["score"])
    counts = {s.value: job.applications.filter(status=s.value).count() for s in Application.Status}
    return render(request, "recruiters/applicants.html", {"job": job, "rows": rows, "status": status,
                                                          "statuses": Application.Status.choices, "counts": counts})


@RECRUITER
def export(request, pk):
    job = get_object_or_404(Job, pk=pk, company=request.user.company)
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = f'attachment; filename="applicants_{job.pk}.csv"'
    w = csv.writer(resp)
    w.writerow(["Name", "Email", "Course", "CGPA", "Score", "Matched", "Missing", "Status"])
    for a in job.applications.select_related("student__user"):
        s = a.student
        w.writerow([s, s.user.email, s.get_course_display(), s.cgpa, a.score, a.matched, a.missing, a.get_status_display()])
    return resp


@RECRUITER
def applicant(request, pk):
    """One applicant's full profile + AI match breakdown."""
    a = get_object_or_404(Application.objects.select_related("student__user", "job"), pk=pk, job__company=request.user.company)
    return render(request, "recruiters/applicant.html", {"a": a, "s": a.student, "m": match(a.student, a.job),
                                                         "statuses": Application.Status.choices})


@RECRUITER
def resume(request, pk):
    """Resumes are not public files: only the company the student applied to can open them."""
    a = get_object_or_404(Application, pk=pk, job__company=request.user.company)
    return pdf_response(a.student)


def pdf_response(profile):
    """Send a student's resume PDF, or 404 if there is none (or the file was lost, e.g. after a free-host restart)."""
    if not profile.resume:
        raise Http404("No resume uploaded")
    try:
        f = profile.resume.open("rb")
    except FileNotFoundError:
        raise Http404("Resume file not found") from None
    return FileResponse(f, content_type="application/pdf", filename=f"resume_{profile.user.username}.pdf")
