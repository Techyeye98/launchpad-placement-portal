from django.contrib import admin

from .models import Activity, Notice

admin.site.register(Notice)


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("created", "user", "action")
