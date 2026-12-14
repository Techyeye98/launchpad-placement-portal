from django.db import models
from django.utils import timezone

from recruiters.models import Company
from students.models import COURSES, StudentProfile, split_skills


class Job(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Waiting for TPO"
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"
        REJECTED = "REJECTED", "Rejected"

    TYPES = [("FULL", "Full-time"), ("INTERN", "Internship"), ("PPO", "Internship + PPO")]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="jobs")
    title = models.CharField(max_length=120)
    description = models.TextField()
    skills = models.TextField(help_text="Comma separated required skills")
    job_type = models.CharField(max_length=6, choices=TYPES, default="FULL")
    location = models.CharField(max_length=80, default="Surat")
    ctc_lpa = models.DecimalField("CTC (LPA)", max_digits=5, decimal_places=2, default=3)
    min_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=6)
    max_backlogs = models.PositiveIntegerField(default=0)
    courses = models.CharField(max_length=80, blank=True, help_text="Blank = all courses")
    openings = models.PositiveIntegerField(default=1)
    deadline = models.DateField()
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.title} · {self.company}"

    @property
    def skills_list(self):
        return split_skills(self.skills)

    @property
    def course_list(self):
        return [c for c in self.courses.split(",") if c]

    @property
    def course_labels(self):
        names = dict(COURSES)
        return ", ".join(names.get(c, c) for c in self.course_list) or "All courses"

    @property
    def is_open(self):
        return self.status == self.Status.OPEN and self.deadline >= timezone.localdate()

    def eligibility(self, profile):
        """Return a list of reasons the student cannot apply (empty list = eligible)."""
        reasons = []
        if profile.cgpa < self.min_cgpa:
            reasons.append(f"Needs CGPA {self.min_cgpa}+ (you have {profile.cgpa})")
        if profile.backlogs > self.max_backlogs:
            reasons.append(f"Max {self.max_backlogs} backlog(s) allowed")
        if self.course_list and profile.course not in self.course_list:
            reasons.append(f"Only for {self.course_labels}")
        if not self.is_open:
            reasons.append("Applications are closed")
        return reasons


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "APPLIED", "Applied"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        INTERVIEW = "INTERVIEW", "Interview"
        SELECTED = "SELECTED", "Selected"
        REJECTED = "REJECTED", "Rejected"

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="applications")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.APPLIED)
    score = models.PositiveIntegerField(default=0, help_text="AI match score 0-100 at the time of applying")
    matched = models.TextField(blank=True)
    missing = models.TextField(blank=True)
    note = models.TextField("Cover note", blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("job", "student")
        ordering = ["-score", "applied_at"]

    def __str__(self):
        return f"{self.student} -> {self.job}"
