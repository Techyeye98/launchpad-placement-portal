import pytest
from django.urls import reverse

from accounts.models import User
from ai_engine.models import MockInterview
from jobs.models import Application, Job
from recruiters.models import Company
from tpo.views import analytics

from .conftest import SAMPLE_RESUME, login

pytestmark = pytest.mark.django_db


def test_register_student_creates_profile(client):
    r = client.post(reverse("register", args=["student"]), {
        "first_name": "Test", "last_name": "User", "username": "testu", "email": "t@x.com",
        "password1": "Strong#Pass99", "password2": "Strong#Pass99"})
    assert r.status_code == 302
    u = User.objects.get(username="testu")
    assert u.role == "STUDENT" and u.student


def test_register_recruiter_needs_company_and_is_unapproved(client):
    data = {"first_name": "H", "username": "hr1", "email": "h@x.com", "password1": "Strong#Pass99", "password2": "Strong#Pass99"}
    assert client.post(reverse("register", args=["recruiter"]), data).status_code == 200  # missing company -> form error
    data["company_name"] = "Acme"
    client.post(reverse("register", args=["recruiter"]), data)
    assert Company.objects.get(name="Acme").approved is False


def test_role_pages_are_protected(client, demo):
    assert client.get(reverse("student_home")).status_code == 302  # not logged in -> login page
    login(client, "aarav")
    assert client.get(reverse("tpo_home")).status_code == 403
    assert client.get(reverse("recruiter_home")).status_code == 403
    assert client.get(reverse("dashboard")).url == reverse("student_home")


def test_every_main_page_renders(client, demo):
    pages = {"aarav": ["student_home", "student_profile", "student_jobs", "student_applications", "student_interviews"],
             "zentrix_hr": ["recruiter_home", "company_profile", "job_new"],
             "tpo": ["tpo_home", "tpo_approvals", "tpo_students", "tpo_drives", "tpo_notices"]}
    for user, names in pages.items():
        client.logout()
        login(client, user)
        for n in names:
            assert client.get(reverse(n)).status_code == 200, n


def test_apply_saves_score_and_blocks_duplicates(client, demo):
    login(client, "kabir")
    job = Job.objects.get(title="Frontend Developer Intern")
    client.post(reverse("student_job", args=[job.pk]), {"note": "hi"})
    client.post(reverse("student_job", args=[job.pk]), {"note": "again"})
    apps = Application.objects.filter(job=job, student__user__username="kabir")
    assert apps.count() == 1 and apps[0].score > 0


def test_ineligible_student_cannot_apply(client, demo):
    login(client, "sara")  # CGPA 5.8, 1 backlog
    job = Job.objects.get(title="Systems Engineer")
    client.post(reverse("student_job", args=[job.pk]), {"note": ""})
    assert not Application.objects.filter(job=job, student__user__username="sara").exists()


def test_pending_job_hidden_from_students(client, demo):
    login(client, "aarav")
    job = Job.objects.get(status="PENDING")
    assert job.title not in client.get(reverse("student_jobs")).content.decode()


def test_recruiter_cannot_see_other_company_applicants(client, demo):
    login(client, "tcs_hr")
    other = Job.objects.get(title="ML Engineer (Fresher)")
    assert client.get(reverse("job_applicants", args=[other.pk])).status_code == 404


def test_shortlist_top_n(client, demo):
    login(client, "zentrix_hr")
    job = Job.objects.get(title="ML Engineer (Fresher)")
    before = job.applications.filter(status="APPLIED").order_by("-score").first()
    client.post(reverse("job_applicants", args=[job.pk]), {"top": "1"})
    before.refresh_from_db()
    assert before.status == "SHORTLISTED"


def test_new_job_goes_to_tpo_then_opens(client, demo):
    login(client, "zentrix_hr")
    client.post(reverse("job_new"), {"title": "Data Intern", "job_type": "INTERN", "location": "Surat", "ctc_lpa": "2",
                                     "openings": "2", "skills": "Python, SQL", "description": "x", "min_cgpa": "6",
                                     "max_backlogs": "0", "deadline": "2099-01-01"})
    job = Job.objects.get(title="Data Intern")
    assert job.status == "PENDING"
    client.logout()
    login(client, "tpo")
    client.post(reverse("tpo_approvals"), {"kind": "job", "pk": job.pk, "ok": "1"})
    job.refresh_from_db()
    assert job.status == "OPEN"


def test_tpo_cannot_open_job_of_unverified_company(client, demo):
    login(client, "tpo")
    job = Job.objects.get(status="PENDING")  # Nimbus, not verified
    client.post(reverse("tpo_approvals"), {"kind": "job", "pk": job.pk, "ok": "1"})
    job.refresh_from_db()
    assert job.status == "PENDING"


def test_ai_jd_endpoint_and_csv(client, demo):
    login(client, "zentrix_hr")
    r = client.post(reverse("draft_jd"), {"title": "Python Intern", "skills": "Python, Git"})
    assert r.status_code == 200 and "Python" in r.json()["text"]
    job = Job.objects.get(title="ML Engineer (Fresher)")
    csv = client.get(reverse("job_export", args=[job.pk])).content.decode()
    assert csv.splitlines()[0].startswith("Name,Email")


def test_mock_interview_flow(client, demo):
    login(client, "aarav")
    job = Job.objects.get(title="ML Engineer (Fresher)")
    r = client.post(reverse("student_interviews"), {"job": job.pk})
    iv = MockInterview.objects.get(student__user__username="aarav")
    assert r.url == reverse("student_interview", args=[iv.pk]) and len(iv.questions) == 5
    client.post(r.url, {f"a{i}": "I used Python and pandas in my project" for i in range(5)})
    iv.refresh_from_db()
    assert iv.done and 0 <= iv.overall <= 100


def test_analytics_numbers(demo):
    a = analytics()
    assert a["total"] == 18
    assert a["placed"] == Application.objects.filter(status="SELECTED").values("student").distinct().count()
    assert 0 < a["rate"] < 100 and a["gap"][0]["jobs"] >= a["gap"][-1]["jobs"]


def test_resume_upload_adds_skills(client, demo, tmp_path, settings):
    from django.core.files.uploadedfile import SimpleUploadedFile
    settings.MEDIA_ROOT = tmp_path
    login(client, "sara")
    pdf = SimpleUploadedFile("cv.pdf", SAMPLE_RESUME.read_bytes(), content_type="application/pdf")
    client.post(reverse("student_profile"), {"first_name": "Sara", "email": "s@x.com", "course": "BCA", "grad_year": 2027,
                                             "cgpa": "5.8", "backlogs": 1, "skills": "PHP, mysql", "resume": pdf})
    p = User.objects.get(username="sara").student
    assert "Docker" in p.skills_list and "MySQL" in p.skills_list and p.resume_text


def test_bad_form_values_never_crash(client, demo):
    """Typed-in or tampered values must give a normal page, not a server error (HTTP 500)."""
    login(client, "zentrix_hr")
    job = Job.objects.get(title="ML Engineer (Fresher)")
    url = reverse("job_applicants", args=[job.pk])
    assert client.post(url, {"top": "abc"}).status_code == 302
    assert client.post(url, {"app": "abc", "status": "SELECTED"}).status_code == 404
    assert client.get(url + "?status=junk").status_code == 200
    client.logout()
    login(client, "aarav")
    assert client.post(reverse("student_interviews"), {"job": "abc"}).status_code == 302
    assert client.get(reverse("student_jobs") + "?type=zz&sort=zz").status_code == 200
    client.logout()
    login(client, "tpo")
    assert client.post(reverse("tpo_approvals"), {"kind": "job", "pk": "abc", "ok": "1"}).status_code == 404
    assert client.post(reverse("tpo_approvals"), {}).status_code == 302


def test_admin_created_users_get_profile_and_superuser_is_tpo(client, db):
    User.objects.create_user("s1", password="Demo@1234", role="STUDENT")
    User.objects.create_user("r1", password="Demo@1234", role="RECRUITER", first_name="Acme")
    User.objects.create_superuser("root", "root@x.com", "Demo@1234")
    login(client, "s1")
    assert client.get(reverse("student_home")).status_code == 200
    client.logout()
    login(client, "r1")
    assert client.get(reverse("recruiter_home")).status_code == 200
    assert Company.objects.get(user__username="r1").approved is False
    client.logout()
    login(client, "root")
    assert client.get(reverse("tpo_home")).status_code == 200
    assert client.get(reverse("student_home")).status_code == 403


def test_resume_is_private(client, demo, tmp_path, settings):
    from django.core.files.uploadedfile import SimpleUploadedFile
    settings.MEDIA_ROOT = tmp_path
    p = User.objects.get(username="aarav").student
    p.resume = SimpleUploadedFile("cv.pdf", SAMPLE_RESUME.read_bytes(), content_type="application/pdf")
    p.save()
    assert client.get("/media/" + p.resume.name).status_code == 404  # no public URL
    login(client, "aarav")
    assert client.get(reverse("student_resume")).status_code == 200  # owner
    client.logout()
    login(client, "zentrix_hr")  # aarav applied to Zentrix
    app = Application.objects.get(student=p, job__company__name="Zentrix AI")
    assert client.get(reverse("applicant_resume", args=[app.pk])).status_code == 200
    client.logout()
    login(client, "tcs_hr")  # aarav never applied to TCS
    assert client.get(reverse("applicant_resume", args=[app.pk])).status_code == 404


def test_student_cannot_open_pending_job_or_its_roadmap(client, demo):
    login(client, "aarav")
    job = Job.objects.get(status="PENDING")
    assert client.get(reverse("student_job", args=[job.pk])).status_code == 404
    assert client.post(reverse("student_roadmap", args=[job.pk])).status_code == 404


def test_blocking_company_rejects_its_pending_jobs(client, demo):
    login(client, "tpo")
    c = Company.objects.get(approved=False)
    client.post(reverse("tpo_approvals"), {"kind": "company", "pk": c.pk, "ok": "0"})
    c.user.refresh_from_db()
    assert c.user.is_active is False
    assert not c.jobs.filter(status="PENDING").exists()
