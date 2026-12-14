from django.conf import settings
from django.db import models


class Notice(models.Model):
    title = models.CharField(max_length=140)
    body = models.TextField()
    pinned = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-pinned", "-created"]

    def __str__(self):
        return self.title


class Activity(models.Model):
    """Simple audit trail: who did what (approvals, status changes, AI calls)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name_plural = "activities"


def log(user, action):
    Activity.objects.create(user=user if getattr(user, "is_authenticated", False) else None, action=action[:200])
