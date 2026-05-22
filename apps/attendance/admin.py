from django.contrib import admin

from .models import AttendanceLog


@admin.register(AttendanceLog)
class AttendanceLogAdmin(admin.ModelAdmin):
    list_display = ("member", "check_in_at", "check_out_at", "source")
    list_filter = ("source", "check_in_at")
    search_fields = ("member__username", "member__first_name", "member__last_name")
