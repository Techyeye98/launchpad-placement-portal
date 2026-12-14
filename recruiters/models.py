from django.conf import settings
from django.db import models


class Company(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="company")
    name = models.CharField(max_length=120)
    industry = models.CharField(max_length=80, blank=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=80, blank=True)
    about = models.TextField(blank=True)
    approved = models.BooleanField(default=False, help_text="TPO verifies the company before its jobs go live")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name
