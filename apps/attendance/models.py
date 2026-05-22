from django.conf import settings
from django.db import models
from django.utils import timezone


class AttendanceLog(models.Model):
    class Source(models.TextChoices):
        FRONT_DESK = "front_desk", "Front Desk"
        KIOSK = "kiosk", "Kiosk"
        MANUAL = "manual", "Manual Entry"

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendance_logs",
    )
    check_in_at = models.DateTimeField(default=timezone.now)
    check_out_at = models.DateTimeField(blank=True, null=True)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.FRONT_DESK)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-check_in_at"]

    def __str__(self):
        return f"{self.member} checked in at {self.check_in_at:%Y-%m-%d %H:%M}"

    @property
    def is_checked_out(self):
        return self.check_out_at is not None
