from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from accounts import views as acc
from recruiters import views as rec
from students import views as stu
from tpo import views as tpo

urlpatterns = [
    path("", acc.home, name="home"),
    path("login/", auth.LoginView.as_view(template_name="accounts/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/<str:role>/", acc.register, name="register"),
    path("dashboard/", acc.dashboard, name="dashboard"),
    # student
    path("s/", stu.home, name="student_home"),
    path("s/profile/", stu.profile, name="student_profile"),
    path("s/profile/resume/", stu.my_resume, name="student_resume"),
    path("s/jobs/", stu.jobs, name="student_jobs"),
    path("s/jobs/<int:pk>/", stu.job_detail, name="student_job"),
    path("s/jobs/<int:pk>/roadmap/", stu.job_roadmap, name="student_roadmap"),
    path("s/applications/", stu.applications, name="student_applications"),
    path("s/applications/<int:pk>/withdraw/", stu.withdraw, name="student_withdraw"),
    path("s/interview/", stu.interviews, name="student_interviews"),
    path("s/interview/<int:pk>/", stu.interview, name="student_interview"),
    # recruiter
    path("r/", rec.home, name="recruiter_home"),
    path("r/company/", rec.company, name="company_profile"),
    path("r/jobs/new/", rec.job_form, name="job_new"),
    path("r/jobs/<int:pk>/edit/", rec.job_form, name="job_edit"),
    path("r/jobs/<int:pk>/close/", rec.close_job, name="job_close"),
    path("r/jobs/<int:pk>/applicants/", rec.applicants, name="job_applicants"),
    path("r/jobs/<int:pk>/export/", rec.export, name="job_export"),
    path("r/applicant/<int:pk>/", rec.applicant, name="applicant"),
    path("r/applicant/<int:pk>/resume/", rec.resume, name="applicant_resume"),
    path("r/ai/jd/", rec.draft_jd, name="draft_jd"),
    # tpo
    path("t/", tpo.home, name="tpo_home"),
    path("t/approvals/", tpo.approvals, name="tpo_approvals"),
    path("t/students/", tpo.students, name="tpo_students"),
    path("t/drives/", tpo.drives, name="tpo_drives"),
    path("t/notices/", tpo.notices, name="tpo_notices"),
    path("t/notices/<int:pk>/delete/", tpo.notice_delete, name="tpo_notice_delete"),
    path("t/export.csv", tpo.export, name="tpo_export"),
    path("admin/", admin.site.urls),
]
# Media files (resume PDFs) are NOT served as public URLs. They are sent only through
# student_resume (the owner) and applicant_resume (a company the student applied to).

admin.site.site_header = "Launchpad · Placement Portal admin"
