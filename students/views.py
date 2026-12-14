from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.utils import role_required, to_int
from ai_engine import coach, interviewer
from ai_engine.matcher import match
from ai_engine.models import MockInterview
from ai_engine.resume_parser import parse_resume
from ai_engine.skills import normalize
from jobs.models import Application, Job
from recruiters.views import pdf_response
from tpo.models import Notice, log

from .forms import ApplyForm, ProfileForm

STUDENT = role_required("STUDENT")


def _open_jobs():
    return Job.objects.filter(status="OPEN", company__approved=True).select_related("company")


def _visible_jobs():
    """Jobs a student may look at: published (open or closed) jobs of verified companies."""
    return Job.objects.filter(status__in=["OPEN", "CLOSED"], company__approved=True).select_related("company")


@STUDENT
def home(request):
    p = request.user.student
    apps = p.applications.select_related("job__company")
    applied = set(apps.values_list("job_id", flat=True))
    recs = []
    for job in _open_jobs():
        if job.is_open and job.id not in applied:
            m = match(p, job)
            recs.append((m["score"], job, m, job.eligibility(p)))
    recs.sort(key=lambda r: -r[0])
    pipeline = {s.label: apps.filter(status=s.value).count() for s in Application.Status}
    return render(request, "students/home.html", {
        "p": p, "recs": recs[:4], "apps": apps[:5], "pipeline": pipeline,
        "notices": Notice.objects.all()[:3], "interviews": p.interviews.all()[:3]})


@STUDENT
def profile(request):
    p = request.user.student
    u = request.user
    form = ProfileForm(request.POST or None, request.FILES or None, instance=p,
                       initial={"first_name": u.first_name, "last_name": u.last_name, "email": u.email})
    if request.method == "POST" and form.is_valid():
        p = form.save(commit=False)
        u.first_name, u.last_name, u.email = (form.cleaned_data[k] for k in ("first_name", "last_name", "email"))
        u.save()
        p.skills = ", ".join(dict.fromkeys(normalize(s) for s in p.skills_list))
        if "resume" in request.FILES:
            try:
                text, info = parse_resume(request.FILES["resume"])
                p.resume_text = text
                new = [s for s in info["skills"] if s.lower() not in {x.lower() for x in p.skills_list}]
                if new:
                    p.skills = ", ".join(p.skills_list + new)
                    messages.info(request, f"Resume read. Added {len(new)} skill(s): {', '.join(new)}")
                if not p.phone and info["phone"]:
                    p.phone = info["phone"]
            except Exception:  # noqa: BLE001 - broken / scanned PDF
                messages.warning(request, "Resume saved, but no text could be read from it (scanned PDF?).")
        p.save()
        log(u, "Updated student profile")
        messages.success(request, "Profile saved.")
        return redirect("student_profile")
    return render(request, "students/profile.html", {"form": form, "p": p})


@STUDENT
def my_resume(request):
    """The student's own resume (media files are not served publicly)."""
    return pdf_response(request.user.student)


@STUDENT
def jobs(request):
    p = request.user.student
    qs = _open_jobs()
    q, jtype, sort = request.GET.get("q", ""), request.GET.get("type", ""), request.GET.get("sort", "match")
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(company__name__icontains=q) | Q(skills__icontains=q))
    if jtype in dict(Job.TYPES):
        qs = qs.filter(job_type=jtype)
    else:
        jtype = ""
    applied = set(p.applications.values_list("job_id", flat=True))
    rows = [(job, match(p, job), job.eligibility(p), job.id in applied) for job in qs]
    if sort == "ctc":
        rows.sort(key=lambda r: -r[0].ctc_lpa)
    elif sort == "deadline":
        rows.sort(key=lambda r: r[0].deadline)
    else:
        rows.sort(key=lambda r: -r[1]["score"])
    return render(request, "students/jobs.html", {"rows": rows, "q": q, "type": jtype, "sort": sort, "types": Job.TYPES})


@STUDENT
def job_detail(request, pk):
    p = request.user.student
    job = get_object_or_404(_visible_jobs(), pk=pk)
    m = match(p, job)
    app = p.applications.filter(job=job).first()
    reasons = job.eligibility(p)
    form = ApplyForm(request.POST or None)
    if request.method == "POST" and app:
        messages.info(request, "You have already applied to this job.")
        return redirect("student_job", pk=pk)
    if request.method == "POST":
        if reasons:
            messages.error(request, "You are not eligible: " + "; ".join(reasons))
        elif form.is_valid():
            a = form.save(commit=False)
            a.job, a.student, a.score = job, p, m["score"]
            a.matched, a.missing = ", ".join(m["matched"]), ", ".join(m["missing"])
            a.save()
            log(request.user, f"Applied to {job}")
            messages.success(request, f"Applied to {job.title}. Match score {m['score']}% saved with your application.")
            return redirect("student_job", pk=pk)
    return render(request, "students/job_detail.html", {"job": job, "m": m, "app": app, "reasons": reasons, "form": form,
                                                         "plan": request.session.get(f"plan_{pk}")})


@STUDENT
@require_POST
def job_roadmap(request, pk):
    p = request.user.student
    job = get_object_or_404(_visible_jobs(), pk=pk)
    plan, source = coach.roadmap(match(p, job)["missing"], job.title)
    request.session[f"plan_{pk}"] = {"weeks": plan, "source": source}
    log(request.user, f"AI roadmap for {job.title} ({source})")
    return redirect(reverse("student_job", args=[pk]) + "#roadmap")


@STUDENT
@require_POST
def withdraw(request, pk):
    app = get_object_or_404(Application, pk=pk, student=request.user.student, status="APPLIED")
    app.delete()
    messages.info(request, "Application withdrawn.")
    return redirect("student_applications")


@STUDENT
def applications(request):
    apps = list(request.user.student.applications.select_related("job__company").order_by("-applied_at"))
    order = ["APPLIED", "SHORTLISTED", "INTERVIEW", "SELECTED"]
    for a in apps:  # build the 4-step progress bar: done / now / todo
        if a.status == "REJECTED":
            a.steps = [("Applied", "done"), ("Rejected", "now"), ("Interview", ""), ("Selected", "")]
        else:
            cur = order.index(a.status)
            final = a.status == "SELECTED"  # last step reached = everything done
            a.steps = [(s.title(), "done" if i < cur or final else "now" if i == cur else "") for i, s in enumerate(order)]
    return render(request, "students/applications.html", {"apps": apps})


@STUDENT
def interviews(request):
    p = request.user.student
    if request.method == "POST":
        job = _visible_jobs().filter(pk=to_int(request.POST.get("job"), 0)).first()
        role = job.title if job else (request.POST.get("role") or "Software Developer Fresher")
        skills = job.skills_list if job else p.skills_list
        qs, source = interviewer.make_questions(role, skills[:5])
        iv = MockInterview.objects.create(student=p, job=job, role_title=role, questions=qs, source=source)
        log(request.user, f"Started mock interview: {role} ({source})")
        return redirect("student_interview", pk=iv.pk)
    jobs = list(_visible_jobs().filter(applications__student=p))
    jobs += [j for j in _open_jobs()[:8] if j not in jobs]
    return render(request, "students/interviews.html", {"items": p.interviews.all(), "jobs": jobs})


@STUDENT
def interview(request, pk):
    iv = get_object_or_404(MockInterview, pk=pk, student=request.user.student)
    if request.method == "POST" and not iv.done:
        iv.answers = [request.POST.get(f"a{i}", "").strip()[:2000] for i in range(len(iv.questions))]
        iv.feedback, iv.overall, iv.summary, src = interviewer.evaluate(iv.questions, iv.answers, iv.role_title)
        iv.source = f"{iv.source} / scored by {src}"
        iv.save()
        log(request.user, f"Finished mock interview #{iv.pk}: {iv.overall}/100")
        return redirect("student_interview", pk=pk)
    rows = list(zip(iv.questions, iv.answers or [""] * len(iv.questions), iv.feedback or [{}] * len(iv.questions)))
    return render(request, "students/interview.html", {"iv": iv, "rows": rows})
