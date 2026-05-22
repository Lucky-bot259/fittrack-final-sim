from django.conf import settings
from django.db import models


class Feedback(models.Model):
    class Category(models.TextChoices):
        FACILITY = "facility", "Facility"
        COACHING = "coaching", "Coaching"
        MEMBERSHIP = "membership", "Membership"
        SERVICE = "service", "Service"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NEW = "new", "New"
        REVIEWED = "reviewed", "Reviewed"
        RESOLVED = "resolved", "Resolved"

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_entries",
    )
    coach = models.ForeignKey(
        "coaching.CoachProfile",
        on_delete=models.SET_NULL,
        related_name="feedback_entries",
        blank=True,
        null=True,
    )
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.SERVICE)
    rating = models.PositiveSmallIntegerField(default=5)
    subject = models.CharField(max_length=140)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} ({self.submitted_by})"
