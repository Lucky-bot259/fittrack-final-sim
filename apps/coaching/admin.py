from django.contrib import admin

from .models import Appointment, CoachProfile, SessionReport


@admin.register(CoachProfile)
class CoachProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "years_experience", "is_active")
    list_filter = ("is_active", "specialization")
    search_fields = ("user__username", "user__first_name", "user__last_name", "specialization")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("member", "coach", "appointment_date", "start_time", "end_time", "status")
    list_filter = ("status", "coach", "appointment_date")
    search_fields = ("member__username", "coach__user__username", "focus_area")


@admin.register(SessionReport)
class SessionReportAdmin(admin.ModelAdmin):
    list_display = ("appointment", "authored_by", "created_at")
    search_fields = ("appointment__member__username", "appointment__coach__user__username", "summary")
