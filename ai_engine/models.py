from django.db import models

from jobs.models import Job
from students.models import StudentProfile


class MockInterview(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="interviews")
    job = models.ForeignKey(Job, on_delete=models.SET_NULL, null=True, blank=True)
    role_title = models.CharField(max_length=120)
    questions = models.JSONField(default=list)
    answers = models.JSONField(default=list)
    feedback = models.JSONField(default=list)
    overall = models.PositiveIntegerField(null=True, blank=True)
    summary = models.TextField(blank=True)
    source = models.CharField(max_length=60, blank=True, help_text="Which model wrote the questions")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    @property
    def done(self):
        return self.overall is not None
