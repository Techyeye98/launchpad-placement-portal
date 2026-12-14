from accounts.utils import user_role
from ai_engine import llm

NAV = {
    "STUDENT": [("student_home", "Home", "home"), ("student_jobs", "Jobs", "briefcase"),
                ("student_applications", "Tracker", "layers"), ("student_interviews", "Interview", "mic"),
                ("student_profile", "Profile", "user")],
    "RECRUITER": [("recruiter_home", "Home", "home"), ("job_new", "Post job", "plus"),
                  ("company_profile", "Company", "building")],
    "TPO": [("tpo_home", "Insights", "chart"), ("tpo_approvals", "Approvals", "shield"),
            ("tpo_drives", "Drives", "briefcase"), ("tpo_students", "Students", "users"), ("tpo_notices", "Notices", "bell")],
}
# pages that should highlight a parent nav item
PARENT = {"student_job": "student_jobs", "student_interview": "student_interviews", "job_applicants": "recruiter_home",
          "applicant": "recruiter_home", "job_edit": "job_new"}


def site(request):
    """Values every page needs: brand, AI status chip, the left rail for the user's role."""
    ctx = {"BRAND": "Launchpad", "AI_MODEL": llm.model_name()}
    u = getattr(request, "user", None)
    if u and u.is_authenticated:
        role = user_role(u)
        here = getattr(request.resolver_match, "url_name", "") or ""
        ctx["nav"] = NAV.get(role, [])
        ctx["nav_here"] = PARENT.get(here, here)
        ctx["role_label"] = {"STUDENT": "Student", "RECRUITER": "Recruiter", "TPO": "Placement Cell"}[role]
    return ctx
