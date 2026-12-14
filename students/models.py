from django.conf import settings
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models

COURSES = [("BCA", "BCA"), ("BCA-AI", "BCA (AI & DA)"), ("BBA", "BBA"), ("BCOM", "B.Com"), ("MSCIT", "M.Sc IT")]


def split_skills(text):
    seen, out = set(), []
    for s in (text or "").split(","):
        s = s.strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student")
    enrollment_no = models.CharField(max_length=20, blank=True)
    course = models.CharField(max_length=10, choices=COURSES, default="BCA-AI")
    grad_year = models.PositiveIntegerField(default=2027)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0,
                               validators=[MinValueValidator(0), MaxValueValidator(10)])
    backlogs = models.PositiveIntegerField(default=0)
    phone = models.CharField(max_length=15, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated, e.g. Python, SQL, Power BI")
    bio = models.TextField(blank=True)
    github = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    resume = models.FileField(upload_to="resumes/", blank=True,
                              validators=[FileExtensionValidator(["pdf"])])
    resume_text = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    @property
    def skills_list(self):
        return split_skills(self.skills)

    @property
    def is_placed(self):
        return self.applications.filter(status="SELECTED").exists()

    @property
    def completeness(self):
        """Profile strength 0-100 shown on the dashboard."""
        checks = [self.enrollment_no, self.cgpa, self.phone, len(self.skills_list) >= 3, self.bio, self.resume,
                  self.github or self.linkedin]
        return round(100 * sum(bool(c) for c in checks) / len(checks))
