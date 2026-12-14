from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "enrollment_no", "course", "cgpa", "grad_year")
    list_filter = ("course", "grad_year")
    search_fields = ("user__first_name", "user__last_name", "enrollment_no", "skills")
