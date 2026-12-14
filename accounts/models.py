from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """One login table for everyone; the role decides which dashboard they see."""

    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        RECRUITER = "RECRUITER", "Recruiter"
        TPO = "TPO", "Training & Placement Officer"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)

    @property
    def initials(self):
        name = self.get_full_name() or self.username
        return "".join(w[0] for w in name.split()[:2]).upper()
