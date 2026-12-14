from django.contrib import admin

from .models import MockInterview


@admin.register(MockInterview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("student", "role_title", "overall", "created")
