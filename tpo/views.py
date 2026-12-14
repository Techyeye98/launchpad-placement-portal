import csv
from collections import Counter

from django.contrib import messages
from django.db.models import Avg, Count, Max, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import role_required, to_int
from jobs.models import Application, Job
from recruiters.models import Company
from students.models import COURSES, StudentProfile

from .forms import NoticeForm
from .models import Activity, Notice, log

TPO = role_required("TPO")


def analytics():
    """All numbers for the TPO dashboard and the charts (also used in tests)."""
    students = StudentProfile.objects.all()
    placed_ids = set(Application.objects.filter(status="SELECTED").values_list("student_id", flat=True))
    total = students.count()
    by_course = []
    for code, label in COURSES:
        ids = set(students.filter(course=code).values_list("id", flat=True))
        if ids:
            by_course.append({"course": label, "total": len(ids), "placed": len(ids & placed_ids)})
    status = {s.label: Application.objects.filter(status=s.value).count() for s in Application.Status}
    demand = Counter()
    for j in Job.objects.filter(status__in=["OPEN", "CLOSED"]):
        demand.update(j.skills_list)
    supply = Counter()
    for s in students:
        supply.update(x.lower() for x in s.skills_list)
    gap = [{"skill": k, "jobs": v, "students": supply.get(k.lower(), 0)} for k, v in demand.most_common(8)]
    sel = Application.objects.filter(status="SELECTED")
    return {
        "total": total, "placed": len(placed_ids), "rate": round(100 * len(placed_ids) / total) if total else 0,
        "companies": Company.objects.filter(approved=True).count(),
        "open_jobs": Job.objects.filter(status="OPEN").count(), "apps": Application.objects.count(),
        "avg_ctc": round(float(sel.aggregate(a=Avg("job__ctc_lpa"))["a"] or 0), 2),
        "max_ctc": float(sel.aggregate(m=Max("job__ctc_lpa"))["m"] or 0),
        "by_course": by_course, "status": status, "gap": gap,
        "pending": Company.objects.filter(approved=False).count() + Job.objects.filter(status="PENDING").count(),
    }


@TPO
def home(request):
    a = analytics()
    chart = {"course": a["by_course"], "status": a["status"], "gap": a["gap"]}
    recruiters = Company.objects.filter(approved=True).annotate(
        hires=Count("jobs__applications", filter=Q(jobs__applications__status="SELECTED")), posts=Count("jobs", distinct=True)
    ).order_by("-hires")[:5]
    return render(request, "tpo/home.html", {"a": a, "chart": chart, "recruiters": recruiters,
                                             "activity": Activity.objects.select_related("user")[:8]})


@TPO
def approvals(request):
    if request.method == "POST":
        kind, pk, ok = request.POST.get("kind"), to_int(request.POST.get("pk"), 0), request.POST.get("ok") == "1"
        if kind == "company":
            c = get_object_or_404(Company, pk=pk)
            if ok:
                c.approved = True
                c.save()
            else:
                c.user.is_active = False  # blocked company cannot log in
                c.user.save()
                c.jobs.filter(status="PENDING").update(status="REJECTED")  # its waiting posts go with it
            done = f"{'Approved' if ok else 'Blocked'} company {c.name}"
        elif kind == "job":
            j = get_object_or_404(Job, pk=pk)
            if ok and not j.company.approved:
                messages.error(request, "Approve the company first.")
                return redirect("tpo_approvals")
            j.status = "OPEN" if ok else "REJECTED"
            j.save()
            done = f"{'Published' if ok else 'Rejected'} job {j}"
        else:
            messages.error(request, "Unknown request.")
            return redirect("tpo_approvals")
        log(request.user, done)
        messages.success(request, done + ".")
        return redirect("tpo_approvals")
    return render(request, "tpo/approvals.html", {
        "companies": Company.objects.filter(approved=False, user__is_active=True).select_related("user"),
        "jobs": Job.objects.filter(status="PENDING").select_related("company")})


@TPO
def students(request):
    q, course, placed = request.GET.get("q", ""), request.GET.get("course", ""), request.GET.get("placed", "")
    qs = StudentProfile.objects.select_related("user").annotate(
        n=Count("applications"), sel=Count("applications", filter=Q(applications__status="SELECTED")))
    if q:
        qs = qs.filter(Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q) | Q(enrollment_no__icontains=q)
                       | Q(skills__icontains=q))
    if course in dict(COURSES):
        qs = qs.filter(course=course)
    else:
        course = ""
    if placed == "yes":
        qs = qs.filter(sel__gt=0)
    elif placed == "no":
        qs = qs.filter(sel=0)
    return render(request, "tpo/students.html", {"rows": qs.order_by("-cgpa"), "q": q, "course": course,
                                                 "placed": placed, "courses": COURSES})


@TPO
def drives(request):
    jobs = Job.objects.exclude(status="PENDING").select_related("company").annotate(
        n=Count("applications"), sel=Count("applications", filter=Q(applications__status="SELECTED"))).order_by("-created")
    return render(request, "tpo/drives.html", {"jobs": jobs})


@TPO
def notices(request):
    form = NoticeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        log(request.user, f"Posted notice {form.instance.title}")
        messages.success(request, "Notice published to all students.")
        return redirect("tpo_notices")
    return render(request, "tpo/notices.html", {"form": form, "items": Notice.objects.all()})


@TPO
@require_POST
def notice_delete(request, pk):
    n = get_object_or_404(Notice, pk=pk)
    log(request.user, f"Deleted notice {n.title}")
    n.delete()
    messages.info(request, "Notice deleted.")
    return redirect("tpo_notices")


@TPO
def export(request):
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="placement_report.csv"'
    w = csv.writer(resp)
    w.writerow(["Student", "Enrollment", "Course", "CGPA", "Company", "Job", "CTC (LPA)", "Score", "Status", "Applied on"])
    for a in Application.objects.select_related("student__user", "job__company").order_by("student__user__first_name"):
        s = a.student
        w.writerow([s, s.enrollment_no, s.get_course_display(), s.cgpa, a.job.company.name, a.job.title, a.job.ctc_lpa,
                    a.score, a.get_status_display(), a.applied_at.date()])
    return resp
