from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=80, db_index=True)
    module = models.CharField(max_length=80, db_index=True)
    target_label = models.CharField(max_length=255, blank=True)
    target_reference = models.CharField(max_length=120, blank=True)
    message = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["module", "action"]),
            models.Index(fields=["created_at", "module"]),
        ]

    def __str__(self):
        actor = self.actor.username if self.actor else "System"
        return f"{self.created_at:%Y-%m-%d %H:%M} {actor} {self.action} {self.module}"
